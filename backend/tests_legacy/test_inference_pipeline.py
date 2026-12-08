
from database.neo4j_connection import Neo4jConnection
from graph.family_retriever import FamilyRetriever
from pipeline.inference_pipeline import InferencePipeline


def main():
    connection = Neo4jConnection()

    try:
        retriever = FamilyRetriever(connection)

        pipeline = InferencePipeline(
            graph_retriever=retriever
        )

        result = pipeline.run(
            ego_id="P006",
            target_id="P007",
        )

        print("\n" + "=" * 70)
        print("TUTURIN - END-TO-END INFERENCE PIPELINE")
        print("=" * 70)

        print("\nSUCCESS:", result.get("success"))
        print("STATUS:", result.get("status"))

        if not result.get("success"):
            print("\nERROR:")
            print(result.get("error"))
            return

        print("\nPERSON PAIR:")
        print("EGO:", result.get("ego_id"))
        print("TARGET:", result.get("target_id"))

        print("\nFINAL INFERENCE:")
        final_result = result.get("result", {})

        print("TERM ID:", final_result.get("selected_term_id"))
        print("TERM NAME:", final_result.get("selected_term_name"))
        print("CANDIDATES:", final_result.get("candidate_count"))

        print("\nRULE EVIDENCE:")
        for evidence in final_result.get("evidence", []):
            print(
                "RULE:",
                evidence.get("rule_id"),
                "| RELATIONSHIP:",
                evidence.get("relationship_type"),
                "| STATUS:",
                evidence.get("status"),
            )

        print("\nPIPELINE STAGES:")

        for stage_name, stage_result in result.get(
            "stages", {}
        ).items():
            if stage_result is None:
                print(stage_name, "-> NOT EXECUTED")
            else:
                print(
                    stage_name,
                    "->",
                    stage_result.get("status", "COMPLETED"),
                )

        print("\nPROVENANCE:")
        print(result.get("provenance"))

        print("\n" + "=" * 70)
        print("END OF TEST")
        print("=" * 70)

    finally:
        connection.close()


if __name__ == "__main__":
    main()
