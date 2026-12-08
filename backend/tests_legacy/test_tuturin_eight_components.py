"""
TuturIn - Eight Components Integration Test
Version: 1.0.1

Tests the eight core TuturIn components.

Requirements:
- Existing TuturIn source code
- Neo4j database
- pytest
- neo4j Python driver
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# =========================================================
# PROJECT ENVIRONMENT
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")

# Import konfigurasi setelah .env dimuat
import pytest
from neo4j import GraphDatabase

from config import NEO4J_CONFIG

from tuturin_rule_engine import PartuturanRuleEngine

from graph.family_retriever import FamilyRetriever

from analyzer.relationship_analyzer import RelationshipAnalyzer
from analyzer.birth_order_analyzer import BirthOrderAnalyzer

from engine.relationship_code_mapper import RelationshipCodeMapper
from engine.evidence_aggregator import EvidenceAggregator
from engine.inference_engine import InferenceEngine

from pipeline.inference_pipeline import InferencePipeline


# =========================================================
# TEST CONFIGURATION
# =========================================================

TEST_EGO_ID = os.getenv("TUTURIN_TEST_EGO_ID")
TEST_TARGET_ID = os.getenv("TUTURIN_TEST_TARGET_ID")

NEO4J_URI = (
    os.getenv("TUTURIN_NEO4J_URI")
    or os.getenv("NEO4J_URI")
    or ""
)

NEO4J_USER = (
    os.getenv("TUTURIN_NEO4J_USER")
    or os.getenv("NEO4J_USER")
    or os.getenv("NEO4J_USERNAME")
    or ""
)

NEO4J_PASSWORD = (
    os.getenv("TUTURIN_NEO4J_PASSWORD")
    or os.getenv("NEO4J_PASSWORD")
    or ""
)

NEO4J_DATABASE = (
    os.getenv("TUTURIN_NEO4J_DATABASE")
    or os.getenv("NEO4J_DATABASE")
    or getattr(NEO4J_CONFIG, "database", None)
)

# =========================================================
# ASSERTION HELPERS
# =========================================================

def assert_dict(value, message="Expected dictionary"):
    assert isinstance(value, dict), message


def assert_list(value, message="Expected list"):
    assert isinstance(value, list), message


def assert_success(result, component_name):
    assert_dict(
        result,
        f"{component_name} tidak menghasilkan dictionary.",
    )

    assert result.get("success") is True, (
        f"{component_name} gagal. "
        f"Status={result.get('status')}, "
        f"Message={result.get('message')}"
    )


def get_component_version(component):
    """
    Reads version information from either:
    - Class-level VERSION
    - Module-level VERSION
    - Module-level ENGINE_VERSION
    - Module-level RULE_ENGINE_VERSION
    """

    class_version = getattr(
        component,
        "VERSION",
        None,
    )

    if class_version:
        return class_version

    module = sys.modules.get(
        component.__module__
    )

    if module is None:
        return None

    possible_names = (
        "VERSION",
        "ENGINE_VERSION",
        "RULE_ENGINE_VERSION",
        "COMPONENT_VERSION",
    )

    for name in possible_names:
        version = getattr(
            module,
            name,
            None,
        )

        if version:
            return version

    return None


# =========================================================
# NEO4J CONNECTION ADAPTER
# =========================================================

class Neo4jConnectionAdapter:
    """
    Adapts Neo4j Driver to FamilyRetriever's
    connection.session() interface.
    """

    def __init__(self, driver, database=None):
        self.driver = driver
        self.database = database

    def session(self):
        if self.database:
            return self.driver.session(
                database=self.database
            )

        return self.driver.session()


# =========================================================
# FIXTURES
# =========================================================

@pytest.fixture(scope="session")
def neo4j_connection():

    if not NEO4J_URI:
        pytest.skip(
            "TUTURIN_NEO4J_URI atau NEO4J_URI belum dikonfigurasi."
        )

    if not NEO4J_USER or not NEO4J_PASSWORD:
        pytest.skip(
            "Kredensial Neo4j belum dikonfigurasi."
        )

    driver = GraphDatabase.driver(
        NEO4J_URI,
        auth=(
            NEO4J_USER,
            NEO4J_PASSWORD,
        ),
    )

    try:
        driver.verify_connectivity()

        yield Neo4jConnectionAdapter(
            driver=driver,
            database=NEO4J_DATABASE,
        )

    except Exception:
        driver.close()
        raise

    finally:
        driver.close()


@pytest.fixture(scope="session")
def test_person_pair():

    if not TEST_EGO_ID:
        pytest.skip(
            "TUTURIN_TEST_EGO_ID belum dikonfigurasi."
        )

    if not TEST_TARGET_ID:
        pytest.skip(
            "TUTURIN_TEST_TARGET_ID belum dikonfigurasi."
        )

    if TEST_EGO_ID == TEST_TARGET_ID:
        pytest.fail(
            "EGO_ID dan TARGET_ID tidak boleh sama."
        )

    return {
        "ego_id": TEST_EGO_ID,
        "target_id": TEST_TARGET_ID,
    }


@pytest.fixture(scope="session")
def rule_engine():
    return PartuturanRuleEngine()


@pytest.fixture(scope="session")
def relationship_mapper():
    return RelationshipCodeMapper()


@pytest.fixture(scope="session")
def relationship_analyzer():
    return RelationshipAnalyzer()


@pytest.fixture(scope="session")
def birth_order_analyzer():
    return BirthOrderAnalyzer()


@pytest.fixture(scope="session")
def evidence_aggregator():
    return EvidenceAggregator()


@pytest.fixture(scope="session")
def inference_engine():
    return InferenceEngine()


@pytest.fixture(scope="session")
def family_retriever(neo4j_connection):
    return FamilyRetriever(
        connection=neo4j_connection,
    )


@pytest.fixture(scope="session")
def inference_pipeline(family_retriever):
    return InferencePipeline(
        graph_retriever=family_retriever,
    )


# =========================================================
# TEST 1 - MASTER DATA RULE ENGINE
# =========================================================

def test_01_rule_engine_repository(rule_engine):

    print("\nTEST 01 - RULE ENGINE")

    diagnostics = rule_engine.validate_repository()

    assert diagnostics is not None

    if isinstance(diagnostics, dict):
        assert diagnostics.get("valid") is True, (
            f"Rule Engine repository tidak valid: {diagnostics}"
        )

    codes = rule_engine.get_all_codes()

    assert codes is not None
    assert len(codes) > 0

    print("Repository valid:", True)
    print("Registered codes:", len(codes))


# =========================================================
# TEST 2 - RELATIONSHIP CODE MAPPER
# =========================================================

def test_02_relationship_mapper_registry(
    relationship_mapper,
):

    print("\nTEST 02 - RELATIONSHIP CODE MAPPER")

    codes = relationship_mapper.get_registered_codes()

    assert codes is not None
    assert len(codes) > 0

    first_code = next(iter(codes))

    assert relationship_mapper.is_registered(
        first_code
    )

    print("Registered mapper codes:", len(codes))


# =========================================================
# TEST 3 - RELATIONSHIP ANALYZER
# =========================================================

def test_03_relationship_analyzer(
    family_retriever,
    relationship_analyzer,
    test_person_pair,
):

    print("\nTEST 03 - RELATIONSHIP ANALYZER")

    retrieval_result = family_retriever.retrieve(
        ego_id=test_person_pair["ego_id"],
        target_id=test_person_pair["target_id"],
    )

    assert_success(
        retrieval_result,
        "FamilyRetriever",
    )

    facts = retrieval_result.get("facts")

    assert_list(
        facts,
        "FamilyRetriever facts bukan list.",
    )

    assert len(facts) > 0, (
        "Tidak ditemukan graph facts. "
        "Pilih pasangan individu yang memiliki hubungan."
    )

    analysis_result = relationship_analyzer.analyze(
        retrieval_result
    )

    assert_success(
        analysis_result,
        "RelationshipAnalyzer",
    )

    analyzed_facts = analysis_result.get("facts")

    assert_list(
        analyzed_facts,
        "RelationshipAnalyzer facts bukan list.",
    )

    assert len(analyzed_facts) > 0

    print("Analyzed facts:", len(analyzed_facts))
    print("Analysis status:", analysis_result.get("status"))


# =========================================================
# TEST 4 - BIRTH ORDER ANALYZER
# =========================================================

def test_04_birth_order_analyzer(
    family_retriever,
    relationship_analyzer,
    birth_order_analyzer,
    test_person_pair,
):

    print("\nTEST 04 - BIRTH ORDER ANALYZER")

    retrieval_result = family_retriever.retrieve(
        ego_id=test_person_pair["ego_id"],
        target_id=test_person_pair["target_id"],
    )

    assert_success(
        retrieval_result,
        "FamilyRetriever",
    )

    analysis_result = relationship_analyzer.analyze(
        retrieval_result
    )

    assert_success(
        analysis_result,
        "RelationshipAnalyzer",
    )

    birth_order_result = (
        birth_order_analyzer.analyze_analysis(
            analysis_result
        )
    )

    assert_success(
        birth_order_result,
        "BirthOrderAnalyzer",
    )

    facts = birth_order_result.get("facts")

    assert_list(
        facts,
        "BirthOrderAnalyzer facts bukan list.",
    )

    assert len(facts) > 0

    print(
        "Birth order status:",
        birth_order_result.get("status"),
    )

    print(
        "Analyzed facts:",
        len(facts),
    )


# =========================================================
# TEST 5 - RELATIONSHIP CODE MAPPING
# =========================================================

def test_05_relationship_mapping(
    family_retriever,
    relationship_analyzer,
    birth_order_analyzer,
    relationship_mapper,
    test_person_pair,
):

    print("\nTEST 05 - RELATIONSHIP MAPPING")

    retrieval_result = family_retriever.retrieve(
        ego_id=test_person_pair["ego_id"],
        target_id=test_person_pair["target_id"],
    )

    assert_success(
        retrieval_result,
        "FamilyRetriever",
    )

    analysis_result = relationship_analyzer.analyze(
        retrieval_result
    )

    assert_success(
        analysis_result,
        "RelationshipAnalyzer",
    )

    birth_order_result = (
        birth_order_analyzer.analyze_analysis(
            analysis_result
        )
    )

    assert_success(
        birth_order_result,
        "BirthOrderAnalyzer",
    )

    mapping_result = relationship_mapper.map_analysis(
        birth_order_result
    )

    assert_success(
        mapping_result,
        "RelationshipCodeMapper",
    )

    facts = mapping_result.get("facts")

    assert_list(
        facts,
        "RelationshipMapper facts bukan list.",
    )

    assert len(facts) > 0

    print("Mapping status:", mapping_result.get("status"))
    print("Mapped facts:", len(facts))
    print("Mapping summary:", mapping_result.get("summary"))


# =========================================================
# TEST 6 - INFERENCE ENGINE
# =========================================================

def test_06_inference_engine(
    family_retriever,
    relationship_analyzer,
    birth_order_analyzer,
    relationship_mapper,
    inference_engine,
    test_person_pair,
):

    print("\nTEST 06 - INFERENCE ENGINE")

    ego_id = test_person_pair["ego_id"]
    target_id = test_person_pair["target_id"]

    retrieval_result = family_retriever.retrieve(
        ego_id=ego_id,
        target_id=target_id,
    )

    assert_success(
        retrieval_result,
        "FamilyRetriever",
    )

    analysis_result = relationship_analyzer.analyze(
        retrieval_result
    )

    assert_success(
        analysis_result,
        "RelationshipAnalyzer",
    )

    birth_order_result = (
        birth_order_analyzer.analyze_analysis(
            analysis_result
        )
    )

    assert_success(
        birth_order_result,
        "BirthOrderAnalyzer",
    )

    mapping_result = relationship_mapper.map_analysis(
        birth_order_result
    )

    assert_success(
        mapping_result,
        "RelationshipCodeMapper",
    )

    inference_result = inference_engine.infer(
        mapping_result=mapping_result,
        ego_id=ego_id,
        target_id=target_id,
    )

    print("\n========== EVIDENCE STRUCTURE DIAGNOSTIC ==========")

    print("\nTOP LEVEL KEYS:")
    print(list(inference_result.keys()))

    print("\nTOP LEVEL EVIDENCE:")
    top_evidence = inference_result.get("evidence")

    print("Type:", type(top_evidence).__name__)
    print(
        "Count:",
        len(top_evidence)
        if isinstance(top_evidence, list)
        else "NOT A LIST"
    )

    inference_data = inference_result.get("inference", {})

    print("\nINFERENCE KEYS:")

    if isinstance(inference_data, dict):

        print(list(inference_data.keys()))

        inference_evidence = inference_data.get("evidence")

        print("\nINFERENCE EVIDENCE:")
        print("Type:", type(inference_evidence).__name__)
        print(
            "Count:",
            len(inference_evidence)
            if isinstance(inference_evidence, list)
            else "NOT A LIST"
        )

        pair_results = inference_data.get("results", [])

        from pprint import pprint

        print("\n========== PAIR EVIDENCE DETAIL ==========")

        for index, item in enumerate(pair_results):

            if not isinstance(item, dict):
                continue

            print(f"\nPAIR {index + 1}")

            print("\nEVIDENCE STRUCTURE:")
            pprint(item.get("evidence"), sort_dicts=False)

            print("\nEVIDENCE SUMMARY:")
            pprint(item.get("evidence_summary"), sort_dicts=False)

            print("\nAGGREGATION:")
            pprint(item.get("aggregation"), sort_dicts=False)

        print("\n========== END PAIR EVIDENCE DETAIL ==========")

        print("\nPAIR RESULTS:")

        if isinstance(pair_results, list):

            for index, item in enumerate(pair_results):

                if not isinstance(item, dict):
                    continue

                print(f"\nPair {index + 1}")
                print("Keys:", list(item.keys()))

                pair_evidence = item.get("evidence")

                print("Evidence type:", type(pair_evidence).__name__)
                print(
                    "Evidence count:",
                    len(pair_evidence)
                    if isinstance(pair_evidence, list)
                    else "NOT A LIST"
                )

    print("\n========== END DIAGNOSTIC ==========\n")

    print("\n========== GLOBAL EVIDENCE AGGREGATION ==========")

    pprint(
        inference_data.get("evidence_aggregation"),
        sort_dicts=False
    )

    print("\n========== CANDIDATE EVIDENCE ==========")

    for index, item in enumerate(pair_results):

        if not isinstance(item, dict):
            continue

        candidates = item.get("candidates", [])

        print(f"\nPAIR {index + 1}")

        for candidate_index, candidate in enumerate(candidates):

            print(f"\nCANDIDATE {candidate_index + 1}")

            if isinstance(candidate, dict):
                print("Keys:", list(candidate.keys()))
                pprint(
                    candidate.get("evidence"),
                    sort_dicts=False
                )

    print("\n========== END GLOBAL DIAGNOSTIC ==========")    
    assert_success(
        inference_result,
        "InferenceEngine",
    )

    inference_data = inference_result.get("inference")

    assert_dict(
        inference_data,
        "InferenceEngine tidak menghasilkan inference.",
    )

    results = inference_data.get("results")

    assert_list(
        results,
        "InferenceEngine results bukan list.",
    )

    pair_result = next(
        (
            item
            for item in results
            if isinstance(item, dict)
            and item.get("ego_id") == ego_id
            and item.get("target_id") == target_id
        ),
        None,
    )

    assert pair_result is not None, (
        "Hasil pasangan ego-target tidak ditemukan."
    )

    print("Inference status:", pair_result.get("status"))
    print("Candidate count:", pair_result.get("candidate_count"))
    print(
        "Evidence count:",
        len(pair_result.get("evidence", [])),
    )


# =========================================================
# TEST 7 - EVIDENCE AGGREGATOR
# =========================================================

def test_07_evidence_aggregator(
    family_retriever,
    relationship_analyzer,
    birth_order_analyzer,
    relationship_mapper,
    inference_engine,
    evidence_aggregator,
    test_person_pair,
):

    print("\nTEST 07 - EVIDENCE AGGREGATOR")

    ego_id = test_person_pair["ego_id"]
    target_id = test_person_pair["target_id"]

    retrieval_result = family_retriever.retrieve(
        ego_id=ego_id,
        target_id=target_id,
    )

    assert_success(
        retrieval_result,
        "FamilyRetriever",
    )

    analysis_result = relationship_analyzer.analyze(
        retrieval_result
    )

    assert_success(
        analysis_result,
        "RelationshipAnalyzer",
    )

    birth_order_result = (
        birth_order_analyzer.analyze_analysis(
            analysis_result
        )
    )

    assert_success(
        birth_order_result,
        "BirthOrderAnalyzer",
    )

    mapping_result = relationship_mapper.map_analysis(
        birth_order_result
    )

    assert_success(
        mapping_result,
        "RelationshipCodeMapper",
    )

    inference_result = inference_engine.infer(
        mapping_result=mapping_result,
        ego_id=ego_id,
        target_id=target_id,
    )

    assert_success(
        inference_result,
        "InferenceEngine",
    )

    aggregated_result = evidence_aggregator.aggregate(
        inference_result
    )

    assert_dict(
        aggregated_result,
        "EvidenceAggregator tidak menghasilkan dictionary.",
    )

    second_result = evidence_aggregator.aggregate(
        aggregated_result
    )

    assert_dict(
        second_result,
        "Agregasi kedua menghasilkan format tidak valid.",
    )

    print("First aggregation: SUCCESS")
    print("Second aggregation: SUCCESS")


# =========================================================
# TEST 8 - FAMILY RETRIEVER
# =========================================================

def test_08_family_retriever(
    family_retriever,
    test_person_pair,
):

    print("\nTEST 08 - FAMILY RETRIEVER")

    result = family_retriever.retrieve(
        ego_id=test_person_pair["ego_id"],
        target_id=test_person_pair["target_id"],
    )

    assert_success(
        result,
        "FamilyRetriever",
    )

    facts = result.get("facts")

    assert_list(
        facts,
        "FamilyRetriever facts bukan list.",
    )

    assert len(facts) > 0, (
        "Tidak ditemukan jalur hubungan."
    )

    path_ids = set()
    fact_ids = set()

    for fact in facts:

        assert isinstance(fact, dict)

        assert (
            fact.get("ego_id")
            == test_person_pair["ego_id"]
        )

        assert (
            fact.get("target_id")
            == test_person_pair["target_id"]
        )

        assert fact.get("fact_id")
        assert fact.get("path_id")

        path = fact.get("path")

        assert_dict(path)

        assert path.get("path_id") == fact["path_id"]

        nodes = path.get("nodes")
        edges = path.get("edges")

        assert_list(nodes)
        assert_list(edges)

        assert len(nodes) == len(edges) + 1

        path_ids.add(fact["path_id"])
        fact_ids.add(fact["fact_id"])

        for edge in edges:

            assert edge.get("type") in {
                "PARENT_OF",
                "MARRIED_TO",
            }

            assert edge.get("direction") in {
                "UP",
                "DOWN",
                "SPOUSE",
            }

            assert edge.get("start_id") is not None
            assert edge.get("end_id") is not None

            assert isinstance(
                edge.get("properties"),
                dict,
            )

    assert len(path_ids) == len(facts), (
        "Ditemukan path_id duplikat."
    )

    assert len(fact_ids) == len(facts), (
        "Ditemukan fact_id duplikat."
    )

    print("Retrieval status:", result.get("status"))
    print("Total paths:", len(facts))
    print("Unique path IDs:", len(path_ids))
    print("Unique fact IDs:", len(fact_ids))
    print("Summary:", result.get("summary"))


# =========================================================
# TEST 9 - FULL PIPELINE INTEGRATION
# =========================================================

def test_09_full_pipeline(
    inference_pipeline,
    test_person_pair,
):

    print("\nTEST 09 - FULL PIPELINE INTEGRATION")

    ego_id = test_person_pair["ego_id"]
    target_id = test_person_pair["target_id"]

    result = inference_pipeline.run(
        ego_id=ego_id,
        target_id=target_id,
    )

    assert_success(
        result,
        "InferencePipeline",
    )

    assert result.get("ego_id") == ego_id
    assert result.get("target_id") == target_id

    final_result = result.get("result")

    assert_dict(
        final_result,
        "Final result tidak valid.",
    )

    stages = result.get("stages")

    assert_dict(
        stages,
        "Pipeline stages tidak valid.",
    )

    expected_stages = [
        "family_retrieval",
        "relationship_analysis",
        "birth_order_analysis",
        "relationship_mapping",
        "rule_engine_inference",
    ]

    for stage_name in expected_stages:

        stage_result = stages.get(stage_name)

        assert_dict(
            stage_result,
            f"Stage {stage_name} tidak ditemukan.",
        )

        assert stage_result.get("success") is True, (
            f"Stage {stage_name} gagal."
        )

    assert isinstance(
        final_result.get("candidates"),
        list,
    )

    # ==============================================
    # EVIDENCE CONTRACT VALIDATION
    # ==============================================

    assert isinstance(
        final_result.get("evidence"),
        dict,
    ), "Evidence metadata harus berupa dictionary."

    assert isinstance(
        final_result.get("evidence_items"),
        list,
    ), "Evidence items harus berupa list."

    assert isinstance(
        final_result.get("evidence_summary"),
        dict,
    ), "Evidence summary harus berupa dictionary."

    assert isinstance(
        final_result.get("evidence_count"),
        int,
    ), "Evidence count harus berupa integer."

    assert final_result["evidence_count"] == (
        final_result["evidence"]["evidence_count"]
    ), "Evidence count tidak sesuai dengan metadata."

    assert final_result["evidence_count"] == (
        final_result["evidence_summary"]["evidence_count"]
    ), "Evidence count tidak sesuai dengan evidence summary."

    print(
        "Evidence metadata:",
        final_result["evidence"],
    )

    print(
        "Actual evidence items:",
        len(final_result["evidence_items"]),
    )

    print(
        "Evidence count:",
        final_result["evidence_count"],
    )

# =========================================================
# TEST 10 - PIPELINE INPUT VALIDATION
# =========================================================

def test_10_pipeline_invalid_input(
    inference_pipeline,
):

    print("\nTEST 10 - PIPELINE INPUT VALIDATION")

    with pytest.raises(ValueError):
        inference_pipeline.run(
            ego_id="",
            target_id="P007",
        )

    with pytest.raises(ValueError):
        inference_pipeline.run(
            ego_id="P006",
            target_id="",
        )

    with pytest.raises(ValueError):
        inference_pipeline.run(
            ego_id="P006",
            target_id="P006",
        )

    print("Invalid input validation: SUCCESS")


# =========================================================
# TEST 11 - COMPONENT VERSION CHECK
# =========================================================

def test_11_component_versions():

    print("\nTEST 11 - COMPONENT VERSIONS")

    expected_versions = {
        "Rule Engine": (
            PartuturanRuleEngine,
            "3.0.1",
        ),

        "RelationshipCodeMapper": (
            RelationshipCodeMapper,
            "3.1.2",
        ),

        "RelationshipAnalyzer": (
            RelationshipAnalyzer,
            "1.3.0",
        ),

        "BirthOrderAnalyzer": (
            BirthOrderAnalyzer,
            "1.1.0",
        ),

        "EvidenceAggregator": (
            EvidenceAggregator,
            "1.3.0",
        ),

        "InferenceEngine": (
            InferenceEngine,
            "2.1.0",
        ),

        "FamilyRetriever": (
            FamilyRetriever,
            "2.1.0",
        ),

        "InferencePipeline": (
            InferencePipeline,
            "1.1.1",
        ),
    }

    for name, (component, expected_version) in (
        expected_versions.items()
    ):

        actual_version = get_component_version(
            component
        )

        assert actual_version == expected_version, (
            f"{name}: expected {expected_version}, "
            f"got {actual_version}. "
            f"Periksa deklarasi versi pada class atau module "
            f"{component.__module__}."
        )

        print(
            f"{name}: v{actual_version} OK"
        )


# =========================================================
# TEST 12 - NEO4J CONFIGURATION
# =========================================================

def test_12_neo4j_configuration():

    print("\nTEST 12 - NEO4J CONFIGURATION")

    assert NEO4J_URI, "Neo4j URI belum dikonfigurasi."
    assert NEO4J_USER, "Neo4j username belum dikonfigurasi."
    assert NEO4J_PASSWORD, "Neo4j password belum dikonfigurasi."
    assert NEO4J_DATABASE, "Neo4j database belum dikonfigurasi."

    print("URI configured: OK")
    print("Username configured: OK")
    print("Password configured: OK")
    print("Database:", NEO4J_DATABASE)