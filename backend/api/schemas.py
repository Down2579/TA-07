"""Transport only. Call project_turn with the completed ConversationPipeline result."""
import json
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, JsonValue, StringConstraints, model_validator

from .projection import project_result


Identifier = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Question = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
Object = dict[str, JsonValue]


class TransportModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class TurnRequest(TransportModel):
    conversation_id: Identifier
    # FastAPI supplies an already-decoded JSON string to the strict model.
    turn_id: Annotated[UUID, Field(strict=False)]
    expected_version: Annotated[int, Field(ge=0)]
    question: Question


class ProjectedBranch(TransportModel):
    """Extra fields survive only after the public result's allowlist projection."""
    model_config = ConfigDict(extra="allow")
    __pydantic_extra__: dict[str, JsonValue] = Field(init=False)


class Witness(ProjectedBranch):
    term_id: str | None = None
    rule_id: str | None = None
    fact_id: str | None = None
    source_fact_id: str | None = None
    path_id: str | None = None
    ego_id: str | None = None
    target_id: str | None = None


class Decision(ProjectedBranch):
    selected_term_id: str | None = None
    selected_term_name: str | None = None
    evidence_items: list[Witness] | None = None


class Inference(ProjectedBranch):
    status: str
    retrieval_status: str | None = None
    result: Decision | None = None


class Candidate(ProjectedBranch):
    target_id: str
    evidence: list[Witness] | None = None


class ReverseLookup(ProjectedBranch):
    overall_status: Literal["COMPLETED", "PARTIAL", "FAILED"]
    verified_candidates: list[Candidate] | None = None
    term_mismatch_candidates: list[Candidate] | None = None
    incomplete_candidates: list[Candidate] | None = None
    ambiguous_candidates: list[Candidate] | None = None
    failed_candidates: list[Candidate] | None = None
    unresolved_candidates: list[Candidate] | None = None


class PublicResult(TransportModel):
    success: bool
    status: Identifier
    question: str
    message: str
    answer: str
    metadata: Object
    parser: Object | None = None
    extraction: Object | None = None
    entities: Object | None = None
    inference: Inference | None = None
    evidence: Object | None = None
    evidence_items: list[Witness] | None = None
    system_provenance: Object | None = None
    knowledge: Object | None = None
    response: Object | None = None
    reverse_lookup: ReverseLookup | None = None
    overall_status: str | None = None
    explanation: Object | None = None
    clarification: Object | None = None
    previous_result: bool | None = None
    previous_status: str | None = None
    previous_question: str | None = None
    previous_references: list[Object] | None = None
    contextual: bool | None = None
    error: Object | None = None

    @model_validator(mode="before")
    @classmethod
    def from_pipeline(cls, value):
        if not isinstance(value, dict) or "success" not in value or "message" not in value:
            raise ValueError("Expected ConversationPipeline result")
        return project_result(value)


class TurnResponse(TransportModel):
    conversation_id: Identifier
    turn_id: UUID
    version: Annotated[int, Field(ge=1)]
    result: PublicResult

    def to_json(self) -> str:
        """Encode transport UUIDs explicitly and preserve absent versus explicit null."""
        payload = self.model_dump(mode="python", exclude_unset=True)
        payload["turn_id"] = str(self.turn_id)
        return json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def project_turn(request: TurnRequest, *, version: int, result: dict) -> TurnResponse:
    return TurnResponse(conversation_id=request.conversation_id, turn_id=request.turn_id,
                        version=version, result=result)
