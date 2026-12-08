
from nlp.question_parser import QuestionParser


def main():

    parser = QuestionParser()

    test_cases = [
        {
            "name": "EXPLICIT EGO AND TARGET",
            "question": (
                "Saya Hutagurgur, apa hubungan saya dengan Hariara?"
            ),
            "expected_status": "PARSED",
            "expected_ego": "Hutagurgur",
            "expected_target": "Hariara",
        },
        {
            "name": "REVERSED EGO AND TARGET",
            "question": (
                "Apa hubungan Hariara dengan Hutagurgur?"
            ),
            "expected_status": "PARSED",
            "expected_ego": "Hariara",
            "expected_target": "Hutagurgur",
        },
        {
            "name": "GENERAL KNOWLEDGE",
            "question": (
                "Apa itu partuturan Batak Toba?"
            ),
            "expected_status": "GENERAL_QUERY",
            "expected_ego": None,
            "expected_target": None,
        },
        {
            "name": "MISSING EGO IDENTITY",
            "question": (
                "Siapa hubungan saya dengan Hariara?"
            ),
            "expected_status": "NEEDS_CLARIFICATION",
            "expected_ego": None,
            "expected_target": "Hariara",
        },
        {
            "name": "PRONOUN TARGET",
            "question": (
                "Apa hubungan saya dengan dia?"
            ),
            "expected_status": "NEEDS_CLARIFICATION",
            "expected_ego": None,
            "expected_target": None,
        },
        {
            "name": "UNKNOWN EXPLICIT EGO",
            "question": (
                "Saya NamaTidakTerdaftarTuturIn, "
                "apa hubungan saya dengan Hariara?"
            ),
            "expected_status": "PARSED",
            "expected_ego": "NamaTidakTerdaftarTuturIn",
            "expected_target": "Hariara",
        },
    ]

    print("=" * 75)
    print("TUTURIN - QUESTION PARSER V1.2.0")
    print("=" * 75)

    passed = 0
    failed = 0

    for index, case in enumerate(test_cases, start=1):

        print(f"\nTEST {index} - {case['name']}")
        print("QUESTION:", case["question"])

        result = parser.parse(case["question"])

        print("STATUS:", result.get("status"))

        if not result.get("success"):
            print("ERROR:", result.get("error"))
            print("TEST RESULT: FAIL")
            failed += 1
            print("-" * 75)
            continue

        extraction = result["extraction"]

        print("INTENT:", extraction["intent"])
        print("EGO:", extraction["ego_name"])
        print("TARGET:", extraction["target_name"])
        print("EGO REFERENCE:", extraction["ego_reference"])
        print("TARGET REFERENCE:", extraction["target_reference"])
        print("NEEDS CLARIFICATION:", extraction["needs_clarification"])
        print("CLARIFICATION:", extraction["clarification_reason"])

        checks = [
            result["status"] == case["expected_status"],
            extraction["ego_name"] == case["expected_ego"],
            extraction["target_name"] == case["expected_target"],
        ]

        # Nama ego eksplisit harus diklasifikasikan dengan benar.
        if case["expected_ego"] is not None:
            checks.append(
                extraction["ego_reference"] == "EXPLICIT_NAME"
            )

        if all(checks):
            print("TEST RESULT: PASS")
            passed += 1
        else:
            print("TEST RESULT: FAIL")
            failed += 1

        print("-" * 75)

    # --------------------------------------------------
    # CONTEXT TEST
    # --------------------------------------------------

    print("\nTEST CONTEXT - USER IDENTITY")

    context_result = parser.parse(
        "Apa hubungan saya dengan Hariara?",
        user_context={
            "ego_name": "Hutagurgur",
        },
    )

    if context_result.get("success"):

        extraction = context_result["extraction"]

        print("STATUS:", context_result["status"])
        print("EGO:", extraction["ego_name"])
        print("TARGET:", extraction["target_name"])
        print("CONTEXT USED:", extraction["context_used"])

        context_checks = [
            context_result["status"] == "PARSED",
            extraction["ego_name"] == "Hutagurgur",
            extraction["target_name"] == "Hariara",
            extraction["context_used"] is True,
        ]

        if all(context_checks):
            print("TEST RESULT: PASS")
            passed += 1
        else:
            print("TEST RESULT: FAIL")
            failed += 1

    else:
        print("ERROR:", context_result.get("error"))
        print("TEST RESULT: FAIL")
        failed += 1

    # --------------------------------------------------
    # SUMMARY
    # --------------------------------------------------

    total = passed + failed

    print("\n" + "=" * 75)
    print("QUESTION PARSER TEST SUMMARY")
    print("=" * 75)
    print("TOTAL TESTS :", total)
    print("PASSED      :", passed)
    print("FAILED      :", failed)

    if failed == 0:
        print("OVERALL     : ALL TESTS PASSED")
    else:
        print("OVERALL     : TESTS FAILED")

    print("=" * 75)


if __name__ == "__main__":
    main()
