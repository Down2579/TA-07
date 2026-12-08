
"""
TuturIn - Central Configuration
Version: 4.0.0

Pusat konfigurasi aplikasi:
- Koneksi Neo4j
- Pengaturan Knowledge Graph
- Tipe relasi
- Batas penelusuran graf
- Pengaturan Rule Engine

Konfigurasi dapat diberikan melalui environment variables.
"""

from dataclasses import dataclass
from os import getenv
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # Environment dapat disuplai dari proses shell.
    load_dotenv = None
if load_dotenv is not None:
    load_dotenv(Path(__file__).resolve().parent / ".env", override=False)
from typing import Optional


# ============================================================
# ENVIRONMENT HELPERS
# ============================================================

def get_env(
    key: str,
    default: Optional[str] = None,
    required: bool = False
) -> str:
    value = getenv(key, default)

    if required and (value is None or not value.strip()):
        raise ValueError(
            f"Konfigurasi wajib belum diatur: {key}"
        )

    return value.strip() if value else ""


def get_int_env(
    key: str,
    default: int,
    minimum: int = 1
) -> int:
    raw_value = get_env(key, str(default))

    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError(
            f"Nilai konfigurasi {key} harus berupa integer."
        ) from exc

    if value < minimum:
        raise ValueError(
            f"Nilai konfigurasi {key} minimal {minimum}."
        )

    return value


# ============================================================
# NEO4J CONFIGURATION
# ============================================================

@dataclass(frozen=True)
class Neo4jConfig:
    uri: str
    username: str
    password: str
    database: str

    @classmethod
    def from_env(cls):
        return cls(
            uri=get_env(
                "NEO4J_URI",
                "bolt://localhost:7687"
            ),
            username=get_env(
                "NEO4J_USERNAME",
                "neo4j"
            ),
            password=get_env(
                "NEO4J_PASSWORD",
                ""
            ),
            database=get_env(
                "NEO4J_DATABASE",
                "partuturan"
            )
        )


# ============================================================
# KNOWLEDGE GRAPH CONFIGURATION
# ============================================================

@dataclass(frozen=True)
class GraphConfig:
    person_label: str
    person_id_property: str
    person_name_property: str
    person_gender_property: str
    person_clan_property: str
    person_generation_property: str

    parent_relationship: str
    spouse_relationship: Optional[str]

    max_traversal_depth: int

    @classmethod
    def from_env(cls):
        spouse_relationship = get_env(
            "NEO4J_SPOUSE_RELATIONSHIP",
            ""
        )

        return cls(
            person_label=get_env(
                "KG_PERSON_LABEL",
                "Person"
            ),
            person_id_property=get_env(
                "KG_PERSON_ID_PROPERTY",
                "id"
            ),
            person_name_property=get_env(
                "KG_PERSON_NAME_PROPERTY",
                "name"
            ),
            person_gender_property=get_env(
                "KG_PERSON_GENDER_PROPERTY",
                "gender"
            ),
            person_clan_property=get_env(
                "KG_PERSON_CLAN_PROPERTY",
                "marga"
            ),
            person_generation_property=get_env(
                "KG_PERSON_GENERATION_PROPERTY",
                "generasi"
            ),
            parent_relationship=get_env(
                "KG_PARENT_RELATIONSHIP",
                "PARENT_OF"
            ),
            spouse_relationship=(
                spouse_relationship or None
            ),
            max_traversal_depth=get_int_env(
                "KG_MAX_TRAVERSAL_DEPTH",
                default=8,
                minimum=1
            )
        )


# ============================================================
# RULE ENGINE CONFIGURATION
# ============================================================

@dataclass(frozen=True)
class RuleEngineConfig:
    include_pending_rules: bool
    allow_ambiguous_results: bool

    @classmethod
    def from_env(cls):
        return cls(
            include_pending_rules=(
                get_env(
                    "RULE_INCLUDE_PENDING",
                    "true"
                ).lower() == "true"
            ),
            allow_ambiguous_results=(
                get_env(
                    "RULE_ALLOW_AMBIGUOUS",
                    "true"
                ).lower() == "true"
            )
        )


# ============================================================
# APPLICATION CONFIGURATION
# ============================================================

@dataclass(frozen=True)
class AppConfig:
    environment: str
    debug: bool

    neo4j: Neo4jConfig
    graph: GraphConfig
    rule_engine: RuleEngineConfig

    @classmethod
    def load(cls):
        return cls(
            environment=get_env(
                "APP_ENV",
                "development"
            ),
            debug=(
                get_env(
                    "APP_DEBUG",
                    "false"
                ).lower() == "true"
            ),
            neo4j=Neo4jConfig.from_env(),
            graph=GraphConfig.from_env(),
            rule_engine=RuleEngineConfig.from_env()
        )


# ============================================================
# CONFIGURATION VALIDATION
# ============================================================

def validate_identifier(
    value: Optional[str],
    field_name: str
):
    """
    Validasi nama label, properti, dan relationship type
    yang nantinya digunakan dalam query Cypher dinamis.
    """

    if value is None:
        return

    if not value:
        raise ValueError(
            f"Identifier {field_name} tidak boleh kosong."
        )

    allowed = (
        value.replace("_", "")
        .replace("-", "")
        .isalnum()
    )

    if not allowed:
        raise ValueError(
            f"Identifier {field_name} tidak valid: {value}"
        )


def validate_config(config: AppConfig):
    graph = config.graph

    identifiers = {
        "person_label": graph.person_label,
        "person_id_property": graph.person_id_property,
        "person_name_property": graph.person_name_property,
        "person_gender_property": graph.person_gender_property,
        "person_clan_property": graph.person_clan_property,
        "person_generation_property": graph.person_generation_property,
        "parent_relationship": graph.parent_relationship,
        "spouse_relationship": graph.spouse_relationship
    }

    for field_name, value in identifiers.items():
        validate_identifier(value, field_name)

    if (
        graph.spouse_relationship
        and graph.spouse_relationship
        == graph.parent_relationship
    ):
        raise ValueError(
            "Relasi pasangan tidak boleh sama dengan "
            "relasi orang tua."
        )

    if config.environment not in {
        "development",
        "testing",
        "production"
    }:
        raise ValueError(
            "APP_ENV harus development, testing, "
            "atau production."
        )


# ============================================================
# GLOBAL CONFIGURATION INSTANCE
# ============================================================

CONFIG = AppConfig.load()

validate_config(CONFIG)


# ============================================================
# CONVENIENCE ACCESSORS
# ============================================================

NEO4J_CONFIG = CONFIG.neo4j
GRAPH_CONFIG = CONFIG.graph
RULE_ENGINE_CONFIG = CONFIG.rule_engine
