from database.neo4j_connection import Neo4jConnection
from graph.entity_resolver import EntityResolver


def main():

    print("=" * 75)
    print("TUTURIN - ENTITY RESOLVER V1.0.0")
    print("=" * 75)

    connection = Neo4jConnection()

    try:

        connection.verify_connection()

        resolver = EntityResolver(connection)

        # ==============================================
        # TEST 1 - RESOLVE HUTAGURGUR
        # ==============================================

        print("\nTEST 1 - HUTAGURGUR")

        result = resolver.resolve("Hutagurgur")

        print("STATUS:", result["status"])
        print("PERSON ID:", result["person_id"])
        print("PERSON:", result["person"])
        print("CANDIDATES:", result["candidate_count"])

        if result["status"] == "RESOLVED":

            print("TEST RESULT: PASS")

        else:

            print("TEST RESULT: FAIL")

        # ==============================================
        # TEST 2 - RESOLVE HARIARA
        # ==============================================

        print("\nTEST 2 - HARIARA")

        result = resolver.resolve("Hariara")

        print("STATUS:", result["status"])
        print("PERSON ID:", result["person_id"])
        print("PERSON:", result["person"])
        print("CANDIDATES:", result["candidate_count"])

        if result["status"] == "RESOLVED":

            print("TEST RESULT: PASS")

        else:

            print("TEST RESULT: FAIL")

        # ==============================================
        # TEST 3 - CASE INSENSITIVE
        # ==============================================

        print("\nTEST 3 - CASE INSENSITIVE")

        result = resolver.resolve("hUtAgUrGuR")

        print("STATUS:", result["status"])
        print("PERSON ID:", result["person_id"])

        if result["status"] == "RESOLVED":

            print("TEST RESULT: PASS")

        else:

            print("TEST RESULT: FAIL")

        # ==============================================
        # TEST 4 - NOT FOUND
        # ==============================================

        print("\nTEST 4 - NOT FOUND")

        result = resolver.resolve(
            "NamaIndividuTidakTerdaftar"
        )

        print("STATUS:", result["status"])
        print("MESSAGE:", result["message"])

        if result["status"] == "NOT_FOUND":

            print("TEST RESULT: PASS")

        else:

            print("TEST RESULT: FAIL")

        # ==============================================
        # TEST 5 - RESOLVE MANY
        # ==============================================

        print("\nTEST 5 - RESOLVE MANY")

        result = resolver.resolve_many({
            "ego": "Hutagurgur",
            "target": "Hariara",
        })

        print("STATUS:", result["status"])
        print("SUMMARY:", result["summary"])

        for key, item in result["results"].items():

            print(
                f"{key.upper()}:",
                item["status"],
                item["person_id"],
            )

        if result["status"] == "ALL_RESOLVED":

            print("TEST RESULT: PASS")

        else:

            print("TEST RESULT: FAIL")

        print("\n" + "=" * 75)
        print("ENTITY RESOLVER TEST COMPLETED")
        print("=" * 75)

    finally:

        connection.close()


if __name__ == "__main__":
    main()