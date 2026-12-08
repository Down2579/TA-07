
"""
TuturIn - Conversation Integration Test
Version: 1.2.0

Tests the real end-to-end conversation pipeline using:
- Neo4j
- Ollama / Qwen
- QuestionParser
- EntityResolver
- FamilyRetriever
- InferencePipeline
- Rule Engine
- ResponseGenerator

Test scenarios:
1. Successful relationship inference.
2. Ego not found.
3. Target not found.
4. Needs clarification.
5. General query.
6. Same person validation.
7. Ambiguous entity (conditional).
8. Reverse relationship inference.

Run:
    python -m tests.test_conversation_integration
"""

from __future__ import annotations

import logging
import sys

from typing import Any, Dict, List, Optional, Set

from database.neo4j_connection import Neo4jConnection

from graph.family_retriever import FamilyRetriever
from graph.entity_resolver import EntityResolver

from nlp.ollama_client import OllamaClient
from nlp.question_parser import QuestionParser
from nlp.response_generator import ResponseGenerator

from pipeline.inference_pipeline import InferencePipeline
from pipeline.conversation_pipeline import ConversationPipeline


# =============================================================
# CONFIGURATION
# =============================================================

logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s | %(name)s | %(message)s",
)

LOGGER = logging.getLogger("TuturIn.IntegrationTest")

BASELINE_EGO = "Hutagurgur"
BASELINE_TARGET = "Hariara"

REVERSE_EGO = "Hariara"
REVERSE_TARGET = "Hutagurgur"

EXPECTED_TERM_ID = "PT021"
EXPECTED_TERM_NAME = "Anggi Baoa"

EXPECTED_REVERSE_RELATIONSHIP_CODE = "OLDER_BROTHER"

UNKNOWN_PERSON = "NamaTidakTerdaftarTuturIn"


# =============================================================
# TEST RESULT
# =============================================================

class TestResult:

    def __init__(
        self,
        name: str,
        status: str,
        expected: str,
        actual: str,
        detail: str = "",
    ):

        self.name = name
        self.status = status
        self.expected = expected
        self.actual = actual
        self.detail = detail


# =============================================================
# TEST EXCEPTION
# =============================================================

class TestSkipped(Exception):
    """Raised when a test cannot run because its prerequisite is absent."""


# =============================================================
# INTEGRATION TEST SUITE
# =============================================================

class ConversationIntegrationTest:

    def __init__(self):

        self.connection = None
        self.ollama = None
        self.pipeline = None
        self.entity_resolver = None

        self.results: List[TestResult] = []

    # =========================================================
    # INITIALIZATION
    # =========================================================

    def initialize(self):

        print("=" * 75)
        print("TUTURIN - CONVERSATION INTEGRATION TEST")
        print("VERSION: 1.2.0")
        print("=" * 75)

        print("\n[1] INITIALIZING NEO4J")

        self.connection = Neo4jConnection()

        if not self.connection.verify_connection():
            raise RuntimeError("Neo4j connection failed.")

        print("Neo4j: CONNECTED")

        print("\n[2] INITIALIZING OLLAMA")

        self.ollama = OllamaClient()

        health = self.ollama.health_check()

        if not health.get("model_available", False):
            raise RuntimeError("Qwen model is not available.")

        print("Ollama: CONNECTED")
        print("Model:", health.get("model"))

        print("\n[3] INITIALIZING PIPELINE COMPONENTS")

        family_retriever = FamilyRetriever(
            connection=self.connection
        )

        self.entity_resolver = EntityResolver(
            connection=self.connection
        )

        inference_pipeline = InferencePipeline(
            graph_retriever=family_retriever
        )

        question_parser = QuestionParser(
            ollama_client=self.ollama
        )

        response_generator = ResponseGenerator(
            ollama_client=self.ollama
        )

        self.pipeline = ConversationPipeline(
            question_parser=question_parser,
            entity_resolver=self.entity_resolver,
            inference_pipeline=inference_pipeline,
            response_generator=response_generator,
        )

        print("Components: INITIALIZED")

    # =========================================================
    # PIPELINE EXECUTION
    # =========================================================

    def execute_question(
        self,
        question: str,
    ) -> Dict[str, Any]:

        print("\nQUESTION:")
        print(question)

        result = self.pipeline.run(
            question=question
        )

        if not isinstance(result, dict):
            raise AssertionError(
                "ConversationPipeline must return a dictionary."
            )

        print("\nACTUAL STATUS:")
        print(result.get("status"))

        print("\nMESSAGE:")
        print(result.get("message", "-"))

        if result.get("answer"):
            print("\nANSWER:")
            print(result["answer"])

        return result

    # =========================================================
    # ASSERTION
    # =========================================================

    @staticmethod
    def assert_condition(
        condition: bool,
        message: str,
    ):

        if not condition:
            raise AssertionError(message)

    # =========================================================
    # RESULT MANAGEMENT
    # =========================================================

    def record(
        self,
        name: str,
        status: str,
        expected: str,
        actual: str,
        detail: str = "",
    ):

        self.results.append(
            TestResult(
                name=name,
                status=status,
                expected=expected,
                actual=actual,
                detail=detail,
            )
        )

        print(f"\nRESULT: {status}")

        if status != "PASS":
            print("DETAIL:", detail or actual)

    def run_test(
        self,
        name: str,
        expected: str,
        test_function,
    ):

        try:

            actual = test_function()

            self.record(
                name=name,
                status="PASS",
                expected=expected,
                actual=str(actual),
            )

        except TestSkipped as exc:

            self.record(
                name=name,
                status="SKIP",
                expected=expected,
                actual="TEST_PREREQUISITE_NOT_AVAILABLE",
                detail=str(exc),
            )

        except Exception as exc:

            self.record(
                name=name,
                status="FAIL",
                expected=expected,
                actual=type(exc).__name__,
                detail=str(exc),
            )

            LOGGER.exception(
                "Test failed: %s",
                name,
            )

    # =========================================================
    # RESULT EXTRACTION HELPERS
    # =========================================================

    @staticmethod
    def extract_entity_id(
        entities: Dict[str, Any],
        role: str,
    ) -> Optional[str]:
        """
        Supports the entity result structures used by
        ConversationPipeline.

        Examples:
            entities["ego_id"]
            entities["ego"]["person_id"]
            entities["ego"]["id"]
        """

        if not isinstance(entities, dict):
            return None

        direct_id = entities.get(f"{role}_id")

        if direct_id:
            return str(direct_id)

        role_data = entities.get(role, {})

        if not isinstance(role_data, dict):
            return None

        for key in ("person_id", "id"):

            value = role_data.get(key)

            if value:
                return str(value)

        person = role_data.get("person", {})

        if isinstance(person, dict):

            for key in ("person_id", "id"):

                value = person.get(key)

                if value:
                    return str(value)

        return None

    @staticmethod
    def find_values_by_key(
        data: Any,
        target_keys: Set[str],
    ) -> List[Any]:
        """
        Recursively searches nested dictionaries and lists.

        Used to inspect pipeline stage outputs without
        depending on one particular nesting level.
        """

        found = []

        if isinstance(data, dict):

            for key, value in data.items():

                if key in target_keys:
                    found.append(value)

                found.extend(
                    ConversationIntegrationTest.find_values_by_key(
                        value,
                        target_keys,
                    )
                )

        elif isinstance(data, list):

            for item in data:

                found.extend(
                    ConversationIntegrationTest.find_values_by_key(
                        item,
                        target_keys,
                    )
                )

        return found

    # =========================================================
    # TEST 1 - SUCCESSFUL RELATIONSHIP
    # =========================================================

    def test_successful_relationship(self):

        test_name = "SUCCESSFUL RELATIONSHIP"

        print("\n" + "=" * 75)
        print("TEST 1 -", test_name)
        print("=" * 75)

        question = (
            f"Saya {BASELINE_EGO}, "
            f"apa hubungan saya dengan {BASELINE_TARGET}?"
        )

        result = self.execute_question(question)

        self.assert_condition(
            result.get("status") == "COMPLETED",
            f"Expected COMPLETED, got {result.get('status')}",
        )

        entities = result.get("entities", {})

        self.assert_condition(
            isinstance(entities, dict),
            "Entity result is missing.",
        )

        ego_id = self.extract_entity_id(
            entities,
            "ego",
        )

        target_id = self.extract_entity_id(
            entities,
            "target",
        )

        self.assert_condition(
            bool(ego_id) and bool(target_id),
            "Resolved entity IDs are missing.",
        )

        self.assert_condition(
            ego_id != target_id,
            "Ego and target must be different individuals.",
        )

        inference = result.get("inference", {})

        self.assert_condition(
            isinstance(inference, dict),
            "Inference result is missing.",
        )

        inference_status = inference.get("status")

        self.assert_condition(
            inference_status == "MATCH_FOUND",
            f"Expected MATCH_FOUND, got {inference_status}",
        )

        inference_data = inference.get("result", {})

        self.assert_condition(
            isinstance(inference_data, dict),
            "Rule Engine result is missing.",
        )

        term_id = inference_data.get("selected_term_id")
        term_name = inference_data.get("selected_term_name")

        self.assert_condition(
            term_id == EXPECTED_TERM_ID,
            f"Expected {EXPECTED_TERM_ID}, got {term_id}",
        )

        self.assert_condition(
            term_name == EXPECTED_TERM_NAME,
            f"Expected {EXPECTED_TERM_NAME}, got {term_name}",
        )

        answer = result.get("answer", "")

        self.assert_condition(
            isinstance(answer, str) and bool(answer.strip()),
            "Final answer is empty.",
        )

        self.assert_condition(
            EXPECTED_TERM_NAME.casefold() in answer.casefold(),
            "Final answer does not preserve the selected term.",
        )

        response = result.get("response", {})

        self.assert_condition(
            isinstance(response, dict),
            "Response metadata is missing.",
        )

        source = response.get("source")

        self.assert_condition(
            source in {"QWEN", "DETERMINISTIC"},
            f"Unexpected response source: {source}",
        )

        evidence = result.get("evidence", [])

        self.assert_condition(
            isinstance(evidence, list),
            "Evidence must be a list.",
        )

        self.assert_condition(
            len(evidence) > 0,
            "Successful inference must contain evidence.",
        )

        print("\nENTITY:")
        print("EGO:", ego_id)
        print("TARGET:", target_id)

        print("\nRULE ENGINE:")
        print("STATUS:", inference_status)
        print("TERM ID:", term_id)
        print("TERM NAME:", term_name)

        print("\nRESPONSE:")
        print("SOURCE:", source)
        print("FALLBACK:", response.get("fallback_used"))

        print("\nEVIDENCE COUNT:", len(evidence))

        return (
            f"{result.get('status')} / "
            f"{inference_status} / {term_id}"
        )

    # =========================================================
    # TEST 2 - EGO NOT FOUND
    # =========================================================

    def test_ego_not_found(self):

        test_name = "EGO NOT FOUND"

        print("\n" + "=" * 75)
        print("TEST 2 -", test_name)
        print("=" * 75)

        question = (
            f"Saya {UNKNOWN_PERSON}, "
            f"apa hubungan saya dengan {BASELINE_TARGET}?"
        )

        result = self.execute_question(question)

        actual_status = result.get("status")

        self.assert_condition(
            actual_status == "ENTITY_NOT_FOUND",
            f"Expected ENTITY_NOT_FOUND, got {actual_status}",
        )

        missing = result.get("missing_entities", [])

        self.assert_condition(
            "ego" in missing,
            "Missing entity should identify ego.",
        )

        self.assert_condition(
            not result.get("inference"),
            "Inference must not execute when ego is not found.",
        )

        return actual_status

    # =========================================================
    # TEST 3 - TARGET NOT FOUND
    # =========================================================

    def test_target_not_found(self):

        test_name = "TARGET NOT FOUND"

        print("\n" + "=" * 75)
        print("TEST 3 -", test_name)
        print("=" * 75)

        question = (
            f"Saya {BASELINE_EGO}, "
            f"apa hubungan saya dengan {UNKNOWN_PERSON}?"
        )

        result = self.execute_question(question)

        actual_status = result.get("status")

        self.assert_condition(
            actual_status == "ENTITY_NOT_FOUND",
            f"Expected ENTITY_NOT_FOUND, got {actual_status}",
        )

        missing = result.get("missing_entities", [])

        self.assert_condition(
            "target" in missing,
            "Missing entity should identify target.",
        )

        self.assert_condition(
            not result.get("inference"),
            "Inference must not execute when target is not found.",
        )

        return actual_status

    # =========================================================
    # TEST 4 - NEEDS CLARIFICATION
    # =========================================================

    def test_needs_clarification(self):

        test_name = "NEEDS CLARIFICATION"

        print("\n" + "=" * 75)
        print("TEST 4 -", test_name)
        print("=" * 75)

        question = (
            f"Apa hubungan saya dengan {BASELINE_TARGET}?"
        )

        result = self.execute_question(question)

        actual_status = result.get("status")

        self.assert_condition(
            actual_status == "NEEDS_CLARIFICATION",
            f"Expected NEEDS_CLARIFICATION, got {actual_status}",
        )

        clarification = result.get("clarification", {})

        self.assert_condition(
            clarification.get("required") is True,
            "Clarification must be marked as required.",
        )

        missing = clarification.get("missing", {})

        self.assert_condition(
            missing.get("ego") is True,
            "Ego should be marked as missing.",
        )

        self.assert_condition(
            not result.get("inference"),
            "Inference must not execute without ego identity.",
        )

        return actual_status

    # =========================================================
    # TEST 5 - GENERAL QUERY
    # =========================================================

    def test_general_query(self):

        test_name = "GENERAL QUERY"

        print("\n" + "=" * 75)
        print("TEST 5 -", test_name)
        print("=" * 75)

        question = (
            "Apa yang dimaksud dengan partuturan "
            "dalam budaya Batak Toba?"
        )

        result = self.execute_question(question)

        actual_status = result.get("status")

        self.assert_condition(
            actual_status == "GENERAL_QUERY",
            f"Expected GENERAL_QUERY, got {actual_status}",
        )

        self.assert_condition(
            not result.get("inference"),
            "General query must not trigger relationship inference.",
        )

        return actual_status

    # =========================================================
    # TEST 6 - SAME PERSON
    # =========================================================

    def test_same_person(self):

        test_name = "SAME PERSON VALIDATION"

        print("\n" + "=" * 75)
        print("TEST 6 -", test_name)
        print("=" * 75)

        question = (
            f"Saya {BASELINE_EGO}, "
            f"apa hubungan saya dengan {BASELINE_EGO}?"
        )

        result = self.execute_question(question)

        actual_status = result.get("status")

        self.assert_condition(
            actual_status == "INVALID_RELATIONSHIP_QUERY",
            (
                "Expected INVALID_RELATIONSHIP_QUERY, "
                f"got {actual_status}"
            ),
        )

        entities = result.get("entities", {})

        self.assert_condition(
            isinstance(entities, dict),
            "Resolved entities are missing.",
        )

        ego_id = self.extract_entity_id(
            entities,
            "ego",
        )

        target_id = self.extract_entity_id(
            entities,
            "target",
        )

        self.assert_condition(
            bool(ego_id) and ego_id == target_id,
            "Ego and target should resolve to the same person ID.",
        )

        self.assert_condition(
            not result.get("inference"),
            "Inference must not execute for the same person.",
        )

        print("\nRESOLUTION:")
        print("EGO ID:", ego_id)
        print("TARGET ID:", target_id)

        return actual_status

    # =========================================================
    # DUPLICATE NAME DISCOVERY
    # =========================================================

    def find_duplicate_name(self) -> Optional[Dict[str, Any]]:
        """
        Find an actual duplicate person name in Neo4j.

        Does not create or modify graph data.
        """

        resolver = self.entity_resolver

        query = f"""
        MATCH (person:{resolver.person_label})

        WHERE person.{resolver.name_property} IS NOT NULL

        WITH
            toLower(trim(toString(
                person.{resolver.name_property}
            ))) AS normalized_name,

            collect(
                person.{resolver.name_property}
            ) AS names,

            count(person) AS total

        WHERE
            total > 1
            AND normalized_name <> $excluded_name

        RETURN
            head(names) AS name,
            total AS candidate_count

        ORDER BY normalized_name

        LIMIT 1
        """

        with self.connection.session() as session:

            record = session.run(
                query,
                excluded_name=BASELINE_TARGET.casefold(),
            ).single()

        if record is None:
            return None

        return {
            "name": record["name"],
            "candidate_count": record["candidate_count"],
        }

    # =========================================================
    # TEST 7 - AMBIGUOUS ENTITY
    # =========================================================

    def test_ambiguous_entity(self):

        test_name = "AMBIGUOUS ENTITY"

        print("\n" + "=" * 75)
        print("TEST 7 -", test_name)
        print("=" * 75)

        duplicate = self.find_duplicate_name()

        if duplicate is None:

            raise TestSkipped(
                "Database tidak memiliki nama duplikat "
                "yang dapat digunakan untuk pengujian ini."
            )

        duplicate_name = duplicate["name"]
        expected_candidates = duplicate["candidate_count"]

        print("DUPLICATE NAME:", duplicate_name)
        print("EXPECTED CANDIDATES:", expected_candidates)

        question = (
            f"Saya {duplicate_name}, "
            f"apa hubungan saya dengan {BASELINE_TARGET}?"
        )

        result = self.execute_question(question)

        actual_status = result.get("status")

        self.assert_condition(
            actual_status == "ENTITY_AMBIGUOUS",
            f"Expected ENTITY_AMBIGUOUS, got {actual_status}",
        )

        clarification = result.get("clarification", {})

        self.assert_condition(
            clarification.get("required") is True,
            "Ambiguous identity must require clarification.",
        )

        self.assert_condition(
            clarification.get("reason") == "DUPLICATE_PERSON_NAME",
            "Unexpected ambiguity reason.",
        )

        ambiguous_roles = clarification.get(
            "ambiguous_roles", []
        )

        self.assert_condition(
            "ego" in ambiguous_roles,
            "Ego should be identified as ambiguous.",
        )

        candidates = clarification.get(
            "candidates", {}
        ).get("ego", [])

        self.assert_condition(
            len(candidates) == expected_candidates,
            (
                "Candidate count mismatch. "
                f"Expected {expected_candidates}, got {len(candidates)}"
            ),
        )

        self.assert_condition(
            all(candidate.get("id") for candidate in candidates),
            "Every ambiguous candidate must preserve its person ID.",
        )

        self.assert_condition(
            not result.get("inference"),
            "Inference must not execute for ambiguous identity.",
        )

        print("\nAMBIGUITY:")
        print("STATUS:", actual_status)
        print("CANDIDATES:", len(candidates))

        return actual_status

    # =========================================================
    # TEST 8 - REVERSE RELATIONSHIP
    # =========================================================

    def test_reverse_relationship(self):

        test_name = "REVERSE RELATIONSHIP"

        print("\n" + "=" * 75)
        print("TEST 8 -", test_name)
        print("=" * 75)

        question = (
            f"Saya {REVERSE_EGO}, "
            f"apa hubungan saya dengan {REVERSE_TARGET}?"
        )

        result = self.execute_question(question)

        # -----------------------------------------------------
        # 1. Conversation status
        # -----------------------------------------------------

        self.assert_condition(
            result.get("status") == "COMPLETED",
            (
                "Expected COMPLETED, "
                f"got {result.get('status')}"
            ),
        )

        # -----------------------------------------------------
        # 2. Entity direction
        # -----------------------------------------------------

        entities = result.get("entities", {})

        self.assert_condition(
            isinstance(entities, dict),
            "Entity result is missing.",
        )

        ego_id = self.extract_entity_id(
            entities,
            "ego",
        )

        target_id = self.extract_entity_id(
            entities,
            "target",
        )

        self.assert_condition(
            ego_id == "P007",
            f"Expected reverse ego P007, got {ego_id}",
        )

        self.assert_condition(
            target_id == "P006",
            f"Expected reverse target P006, got {target_id}",
        )

        self.assert_condition(
            ego_id != target_id,
            "Reverse ego and target must be different.",
        )

        # -----------------------------------------------------
        # 3. Inference result
        # -----------------------------------------------------

        inference = result.get("inference", {})

        self.assert_condition(
            isinstance(inference, dict),
            "Inference result is missing.",
        )

        inference_status = inference.get("status")

        self.assert_condition(
            inference_status == "MATCH_FOUND",
            (
                "Expected MATCH_FOUND for reverse relationship, "
                f"got {inference_status}"
            ),
        )

        inference_data = inference.get("result", {})

        self.assert_condition(
            isinstance(inference_data, dict),
            "Rule Engine result is missing.",
        )

        term_id = inference_data.get("selected_term_id")
        term_name = inference_data.get("selected_term_name")

        self.assert_condition(
            bool(term_id),
            "Reverse inference did not select a term ID.",
        )

        self.assert_condition(
            bool(term_name),
            "Reverse inference did not select a term name.",
        )

        # -----------------------------------------------------
        # 4. Birth order validation
        # -----------------------------------------------------

        relative_age_values = self.find_values_by_key(
            inference,
            {"relative_age"},
        )

        normalized_ages = {
            str(value).upper()
            for value in relative_age_values
            if value is not None
        }

        self.assert_condition(
            "YOUNGER" in normalized_ages,
            (
                "Reverse perspective should identify Hariara "
                "as younger than Hutagurgur. "
                f"Actual relative_age values: {relative_age_values}"
            ),
        )

        # -----------------------------------------------------
        # 5. Relationship code validation
        # -----------------------------------------------------

        relationship_codes = self.find_values_by_key(
            inference,
            {
                "mapped_relationship_code",
                "relationship_type_code",
            },
        )

        normalized_codes = {
            str(value).upper()
            for value in relationship_codes
            if value is not None
        }

        self.assert_condition(
            EXPECTED_REVERSE_RELATIONSHIP_CODE in normalized_codes,
            (
                "Expected reverse relationship code "
                f"{EXPECTED_REVERSE_RELATIONSHIP_CODE}, "
                f"actual codes: {relationship_codes}"
            ),
        )

        # -----------------------------------------------------
        # 6. Response validation
        # -----------------------------------------------------

        answer = result.get("answer", "")

        self.assert_condition(
            isinstance(answer, str) and bool(answer.strip()),
            "Reverse relationship answer is empty.",
        )

        self.assert_condition(
            term_name.casefold() in answer.casefold(),
            (
                "Response does not preserve the term selected "
                "by the Rule Engine."
            ),
        )

        response = result.get("response", {})

        self.assert_condition(
            isinstance(response, dict),
            "Response metadata is missing.",
        )

        source = response.get("source")

        self.assert_condition(
            source in {"QWEN", "DETERMINISTIC"},
            f"Unexpected response source: {source}",
        )

        # -----------------------------------------------------
        # 7. Evidence validation
        # -----------------------------------------------------

        evidence = result.get("evidence", [])

        self.assert_condition(
            isinstance(evidence, list),
            "Evidence must be a list.",
        )

        self.assert_condition(
            len(evidence) > 0,
            "Reverse inference must contain evidence.",
        )

        # -----------------------------------------------------
        # 8. Display result
        # -----------------------------------------------------

        print("\nENTITY:")
        print("EGO:", ego_id, "-", REVERSE_EGO)
        print("TARGET:", target_id, "-", REVERSE_TARGET)

        print("\nBIRTH ORDER:")
        print("RELATIVE AGE:", sorted(normalized_ages))

        print("\nRELATIONSHIP MAPPING:")
        print("EXPECTED CODE:", EXPECTED_REVERSE_RELATIONSHIP_CODE)
        print("ACTUAL CODES:", sorted(normalized_codes))

        print("\nRULE ENGINE:")
        print("STATUS:", inference_status)
        print("TERM ID:", term_id)
        print("TERM NAME:", term_name)

        print("\nRESPONSE:")
        print("SOURCE:", source)
        print("FALLBACK:", response.get("fallback_used"))
        print("ANSWER:", answer)

        print("\nEVIDENCE COUNT:", len(evidence))

        return (
            f"{result.get('status')} / "
            f"{inference_status} / "
            f"{term_id} / "
            f"{EXPECTED_REVERSE_RELATIONSHIP_CODE}"
        )

    # =========================================================
    # TEST SUMMARY
    # =========================================================

    def print_summary(self):

        total = len(self.results)

        passed = sum(
            1 for item in self.results
            if item.status == "PASS"
        )

        failed = sum(
            1 for item in self.results
            if item.status == "FAIL"
        )

        skipped = sum(
            1 for item in self.results
            if item.status == "SKIP"
        )

        print("\n")
        print("=" * 90)
        print("TUTURIN - INTEGRATION TEST SUMMARY")
        print("=" * 90)

        print(
            f"{'TEST':35}"
            f"{'EXPECTED':30}"
            f"{'RESULT':10}"
        )

        print("-" * 90)

        for item in self.results:

            print(
                f"{item.name:35}"
                f"{item.expected[:29]:30}"
                f"{item.status:10}"
            )

            if item.status != "PASS":
                print("  ACTUAL:", item.actual)

                if item.detail:
                    print("  DETAIL:", item.detail)

        print("-" * 90)

        print("TOTAL :", total)
        print("PASSED:", passed)
        print("FAILED:", failed)
        print("SKIPPED:", skipped)

        if failed == 0 and total > 0:

            print(
                "\nOVERALL RESULT: "
                "ALL NON-SKIPPED TESTS PASSED"
            )

        else:

            print("\nOVERALL RESULT: TESTS FAILED")

        print("=" * 90)

        return failed == 0

    # =========================================================
    # RUN ALL TESTS
    # =========================================================

    def run(self):

        try:

            self.initialize()

            print("\n[4] EXECUTING INTEGRATION TESTS")

            self.run_test(
                "SUCCESSFUL RELATIONSHIP",
                "COMPLETED / MATCH_FOUND / PT021",
                self.test_successful_relationship,
            )

            self.run_test(
                "EGO NOT FOUND",
                "ENTITY_NOT_FOUND",
                self.test_ego_not_found,
            )

            self.run_test(
                "TARGET NOT FOUND",
                "ENTITY_NOT_FOUND",
                self.test_target_not_found,
            )

            self.run_test(
                "NEEDS CLARIFICATION",
                "NEEDS_CLARIFICATION",
                self.test_needs_clarification,
            )

            self.run_test(
                "GENERAL QUERY",
                "GENERAL_QUERY",
                self.test_general_query,
            )

            self.run_test(
                "SAME PERSON VALIDATION",
                "INVALID_RELATIONSHIP_QUERY",
                self.test_same_person,
            )

            self.run_test(
                "AMBIGUOUS ENTITY",
                "ENTITY_AMBIGUOUS / SKIP",
                self.test_ambiguous_entity,
            )

            self.run_test(
                "REVERSE RELATIONSHIP",
                "COMPLETED / MATCH_FOUND / OLDER_BROTHER",
                self.test_reverse_relationship,
            )

            success = self.print_summary()

            return 0 if success else 1

        except Exception as exc:

            print("\nINTEGRATION TEST INITIALIZATION ERROR")
            print(type(exc).__name__, ":", str(exc))

            LOGGER.exception(
                "Integration test initialization failed."
            )

            return 2

        finally:

            if self.connection is not None:

                self.connection.close()

                print("\nNeo4j connection closed.")


# =============================================================
# ENTRY POINT
# =============================================================

def main():

    suite = ConversationIntegrationTest()

    exit_code = suite.run()

    if exit_code != 0:
        sys.exit(exit_code)


if __name__ == "__main__":
    main()
