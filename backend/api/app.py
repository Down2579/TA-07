"""HTTP adapter for one TuturIn process. Run with uvicorn api.app:app."""
from contextlib import asynccontextmanager
from pathlib import Path
import hmac
import os
import re
import logging

from dotenv import load_dotenv
from redis.exceptions import RedisError

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .bootstrap import NotReady, Runtime, build_resources
from .context_store import InvalidContext, VersionConflict
from .redis_context_store import RedisContextStore, StoreUnavailable, TurnConflict
from .schemas import TurnRequest, TurnResponse, project_turn

logger = logging.getLogger("tuturin.api")
def create_app(factory=build_resources, *, readiness_timeout=3.0, store_factory=RedisContextStore.from_environment):
    @asynccontextmanager
    async def lifespan(app):
        app.state.runtime = Runtime(factory, readiness_timeout)
        load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)
        app.state.token = os.environ.get("TUTURIN_SERVICE_TOKEN", "").strip()
        try:
            app.state.store = store_factory()
        except (ValueError, RedisError, OSError):
            app.state.store = None
        try:
            yield
        finally:
            app.state.runtime.close()
            if app.state.store is not None:
                app.state.store.close()

    app = FastAPI(title="TuturIn", version="4.0", lifespan=lifespan)

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request, exc):
        return JSONResponse({"detail": {"code": "INVALID_REQUEST"}}, status_code=422)

    @app.exception_handler(NotReady)
    async def not_ready(request, exc):
        return JSONResponse({"detail": {"code": "NOT_READY", "dependency": exc.dependency}}, status_code=503)

    @app.exception_handler(StoreUnavailable)
    async def unavailable(request, exc):
        return JSONResponse({"detail": {"code": "NOT_READY", "dependency": "redis"}}, status_code=503)

    def store_for(request):
        store = request.app.state.store
        if store is None:
            raise StoreUnavailable()
        return store

    def configured_token(request):
        token = request.app.state.token
        if not token:
            raise HTTPException(503, detail={"code": "NOT_READY", "dependency": "authentication"})
        return token

    def trusted_owner(request: Request):
        token = configured_token(request)
        headers = request.headers.getlist("authorization")
        scheme, _, supplied = headers[0].partition(" ") if len(headers) == 1 else ("", "", "")
        if scheme.lower() != "bearer" or not hmac.compare_digest(token.encode(), supplied.encode()):
            raise HTTPException(401, detail={"code": "UNAUTHORIZED"}, headers={"WWW-Authenticate": "Bearer"})
        owners = request.headers.getlist("x-tuturin-user-id")
        if len(owners) != 1 or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,127}", owners[0]):
            raise HTTPException(422, detail={"code": "INVALID_OWNER"})
        return owners[0]

    @app.get("/health/live")
    async def live():
        return {"status": "live"}

    @app.get("/health/ready")
    def ready(request: Request):
        configured_token(request)
        store_for(request).check()
        request.app.state.runtime.ready_pipeline()
        return {"status": "ready"}

    @app.post("/v1/conversations/{conversation_id}/turns", response_model=TurnResponse,
              response_model_exclude_unset=True)
    def turn(conversation_id: str, body: TurnRequest, request: Request, owner: str = Depends(trusted_owner)):
        if body.conversation_id != conversation_id:
            raise HTTPException(422, detail={"code": "CONVERSATION_ID_MISMATCH"})
        runtime = request.app.state.runtime

        def process(context, version):
            pipeline = runtime.ready_pipeline()
            try:
                raw = pipeline.run(question=body.question, user_context=context)
            except Exception:
                logger.exception(
                    "PIPELINE_RUN_EXCEPTION | conversation_id=%s",
                    conversation_id
                )
                raise
            reply = project_turn(body, version=version, result=raw)
            result = reply.result
            if not result.success and result.status not in {"RESULT_LIMIT_EXCEEDED", "INVALID_RELATIONSHIP_QUERY"}:
                logger.error(
                    "PIPELINE_RESULT_FAILED | status=%s | inference_status=%s | retrieval_status=%s",
                    result.status,
                    result.inference.status if result.inference else None,
                    result.inference.retrieval_status if result.inference else None
                )
                # Check availability after an upstream failure. A healthy service
                # can still produce a query/processing error (HTTP 500).
                detail = {"code": "PIPELINE_ERROR", "status": result.status}
                if result.inference is not None:
                    detail["inference_status"] = result.inference.status
                    if result.inference.retrieval_status:
                        detail["retrieval_status"] = result.inference.retrieval_status
                try:
                    runtime.ready_pipeline()
                except NotReady as exc:
                    raise HTTPException(503, detail=dict(detail, code="NOT_READY",
                                                         dependency=exc.dependency)) from None
                raise HTTPException(500, detail=detail)
            return reply.to_json()

        try:
            status, payload = store_for(request).execute_turn(owner, body, process)
            return Response(payload, status_code=status, media_type="application/json")
        except TurnConflict as exc:
            raise HTTPException(409, detail={"code": exc.code}) from None
        except VersionConflict:
            raise HTTPException(409, detail={"code": "VERSION_CONFLICT"}) from None
        except InvalidContext:
            raise HTTPException(500, detail={"code": "INVALID_CONTEXT"}) from None
        except (HTTPException, NotReady, StoreUnavailable):
            raise
        except Exception:
            logger.exception(
                "API_INTERNAL_ERROR | conversation_id=%s",
                conversation_id
            )
            raise HTTPException(500, detail={"code": "INTERNAL_ERROR"}) from None

    return app


app = create_app()
