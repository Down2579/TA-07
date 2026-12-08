
import pytest

from knowledge.partuturan_knowledge_base import (
    PartuturanKnowledgeBase,
)


@pytest.fixture
def knowledge_base():
    return PartuturanKnowledgeBase()


def test_knowledge_base_initialization(knowledge_base):
    status = knowledge_base.get_status()

    assert status["component"] == "PartuturanKnowledgeBase"
    assert status["version"] == "1.0.0"
    assert status["loaded"] is True
    assert status["knowledge_count"] > 0


def test_knowledge_count(knowledge_base):
    count = knowledge_base.get_knowledge_count()

    assert isinstance(count, int)
    assert count > 0


def test_recognize_partuturan_question(knowledge_base):
    result = knowledge_base.is_partuturan_question(
        "Apa pengertian Tulang dalam Partuturan Batak Toba?"
    )

    assert result is True


def test_reject_empty_question(knowledge_base):
    result = knowledge_base.search("")

    assert result == []


def test_reject_non_string_question(knowledge_base):
    result = knowledge_base.search(None)

    assert result == []


def test_search_returns_list(knowledge_base):
    result = knowledge_base.search(
        "Apa pengertian Tulang dalam Partuturan Batak Toba?"
    )

    assert isinstance(result, list)


def test_search_result_structure(knowledge_base):
    result = knowledge_base.search(
        "Apa pengertian Tulang dalam Partuturan Batak Toba?"
    )

    if result:
        item = result[0]

        assert isinstance(item, dict)
        assert "id" in item
        assert "judul" in item
        assert "isi" in item


def test_get_knowledge_by_id(knowledge_base):
    all_data = knowledge_base.get_all_knowledge()

    assert all_data

    first_id = str(all_data[0].get("id"))

    result = knowledge_base.get_knowledge_by_id(first_id)

    assert result is not None
    assert str(result.get("id")) == first_id


def test_get_unknown_knowledge_id(knowledge_base):
    result = knowledge_base.get_knowledge_by_id(
        "__ID_TIDAK_DITEMUKAN__"
    )

    assert result is None


def test_invalid_limit(knowledge_base):
    with pytest.raises(ValueError):
        knowledge_base.search(
            "Apa itu Tulang?",
            limit=0,
        )


def test_unverified_flag_type(knowledge_base):
    with pytest.raises(TypeError):
        knowledge_base.search(
            "Apa itu Tulang?",
            include_unverified="true",
        )
