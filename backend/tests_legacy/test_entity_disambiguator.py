
from conversation.entity_disambiguator import EntityDisambiguator


def build_test_data():

    return {
        "success": False,
        "status": "AMBIGUOUS",
        "input_name": "Op. Daniel",
        "normalized_name": "Op. Daniel",
        "candidates": [
            {
                "id": "P100",
                "name": "Op. Daniel",
                "gender": "Laki-laki",
                "marga": "Manurung",
                "generasi": 1,
            },
            {
                "id": "P101",
                "name": "Op. Daniel",
                "gender": "Perempuan",
                "marga": "Manurung",
                "generasi": 1,
            },
        ],
    }


def test_create_pending():

    disambiguator = EntityDisambiguator()

    pending = disambiguator.create_pending(
        build_test_data(),
        role="target",
        original_question=(
            "Saya Ama Very, apa hubungan saya dengan Op. Daniel?"
        ),
    )

    assert pending["status"] == "AWAITING_ENTITY_SELECTION"
    assert pending["candidate_count"] == 2

    print("TEST 1: CREATE PENDING - PASSED")


def test_select_by_gender():

    disambiguator = EntityDisambiguator()

    pending = disambiguator.create_pending(
        build_test_data(),
        role="target",
    )

    result = disambiguator.select(
        pending,
        "yang laki-laki",
    )

    assert result["status"] == "ENTITY_RESOLVED"
    assert result["person_id"] == "P100"

    print("TEST 2: SELECT BY GENDER - PASSED")


def test_select_by_number():

    disambiguator = EntityDisambiguator()

    pending = disambiguator.create_pending(
        build_test_data(),
        role="target",
    )

    result = disambiguator.select(
        pending,
        "2",
    )

    assert result["status"] == "ENTITY_RESOLVED"
    assert result["person_id"] == "P101"

    print("TEST 3: SELECT BY NUMBER - PASSED")


def test_invalid_selection():

    disambiguator = EntityDisambiguator()

    pending = disambiguator.create_pending(
        build_test_data(),
        role="target",
    )

    result = disambiguator.select(
        pending,
        "3",
    )

    assert result["status"] == "ENTITY_SELECTION_INVALID"
    assert result["person_id"] is None

    print("TEST 4: INVALID SELECTION - PASSED")


def test_gender_still_ambiguous():

    data = build_test_data()

    data["candidates"][1]["gender"] = "Laki-laki"

    disambiguator = EntityDisambiguator()

    pending = disambiguator.create_pending(
        data,
        role="target",
    )

    result = disambiguator.select(
        pending,
        "laki-laki",
    )

    assert result["status"] == "ENTITY_SELECTION_INVALID"
    assert result["person_id"] is None

    print("TEST 5: GENDER AMBIGUITY - PASSED")


if __name__ == "__main__":

    test_create_pending()
    test_select_by_gender()
    test_select_by_number()
    test_invalid_selection()
    test_gender_still_ambiguous()

    print("\nALL TESTS PASSED")
