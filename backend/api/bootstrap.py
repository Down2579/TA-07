"""Lazy process-local dependency lifecycle. No service calls during module import."""
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from contextlib import ExitStack
from threading import Lock


class NotReady(Exception):
    def __init__(self, dependency):
        self.dependency = dependency


class Resources:
    def __init__(self, pipeline, connection, ollama, knowledge):
        self.pipeline = pipeline
        self.connection = connection
        self.ollama = ollama
        self.knowledge = knowledge

    def check(self, phase):
        phase("neo4j")
        with self.connection.session() as session:
            if session.run("RETURN 1 AS ok").single()["ok"] != 1:
                raise NotReady("neo4j")
        phase("ollama")
        if not self.ollama.health_check().get("model_available"):
            raise NotReady("ollama")
        phase("knowledge")
        if self.knowledge.get_knowledge_count() < 1:
            raise NotReady("knowledge")

    def close(self):
        self.connection.close()


def build_resources(phase):
    import main
    from pipeline.candidate_verification import PairwiseCandidateVerifier

    with ExitStack() as cleanup:
        phase("neo4j")
        connection = main.Neo4jConnection()
        cleanup.callback(connection.close)
        phase("ollama")
        ollama, _ = main.initialize_ollama()
        phase("pipeline")
        retriever, resolver = main.initialize_graph_components(connection)
        inference = main.InferencePipeline(graph_retriever=retriever)
        phase("knowledge")
        knowledge = main.initialize_knowledge_base()
        phase("pipeline")
        parser, writer, knowledge_writer = main.initialize_nlp_components(ollama)
        pipeline = main.initialize_conversation_pipeline(parser, resolver, inference, writer, knowledge, knowledge_writer)
        pipeline.candidate_verifier = PairwiseCandidateVerifier(retriever, inference)
        resources = Resources(pipeline, connection, ollama, knowledge)
        cleanup.pop_all()
        return resources


class Runtime:
    def __init__(self, factory=build_resources, timeout=3.0):
        self.factory = factory
        self.timeout = timeout
        self.resources = None
        self._worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="tuturin-ready")
        self._lock = Lock()
        self._pending = None
        self._phase = "pipeline"

    def _phase_changed(self, phase):
        self._phase = phase

    def _check(self):
        try:
            if self.resources is None:
                self.resources = self.factory(self._phase_changed)
            self.resources.check(self._phase_changed)
            return self.resources.pipeline
        except Exception:
            raise NotReady(self._phase) from None

    def ready_pipeline(self):
        # A timed-out probe remains the sole active probe until its I/O completes.
        with self._lock:
            if self._pending is None or self._pending.done():
                self._pending = self._worker.submit(self._check)
            probe = self._pending
        try:
            return probe.result(timeout=self.timeout)
        except FutureTimeout:
            raise NotReady(self._phase) from None

    def close(self):
        # Close after any in-flight probe, never underneath a driver operation.
        def cleanup():
            if self.resources is not None:
                self.resources.close()
        self._worker.submit(cleanup)
        self._worker.shutdown(wait=self._pending is None or self._pending.done())
