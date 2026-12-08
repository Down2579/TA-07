
"""
TuturIn - InferencePipeline Output Inspector
Version: 1.0.0

Tujuan:
Memeriksa kontrak output pipeline aktual tanpa mengubah
komponen produksi dan tanpa membuat asumsi struktur.
"""

from pprint import pprint

from database.neo4j_connection import Neo4jConnection
from graph.family_retriever import FamilyRetriever
from pipeline.inference_pipeline import InferencePipeline


EGO_ID = "P006"
TARGET_ID = "P007"


def inspect_value(name, value, depth=0):

    indent = " " * depth

    print(f"\n{indent}{name}")
    print(f"{indent}TYPE: {type(value).__name__}")

    if isinstance(value, dict):

        print(f"{indent}KEYS: {list(value.keys())}")

        for key, item in value.items():

            if isinstance(item, dict):
                print(
                    f"{indent}  {key}: dict "
                    f"(keys={list(item.keys())})"
                )

            elif isinstance(item, list):
                print(
                    f"{indent}  {key}: list "
                    f"(length={len(item)})"
                )

                if item and isinstance(item[0], dict):
                    print(
                        f"{indent}    first item keys: "
                        f"{list(item[0].keys())}"
                    )

            else:
                print(
                    f"{indent}  {key}: {repr(item)[:250]}"
                )

    elif isinstance(value, list):

        print(f"{indent}LENGTH: {len(value)}")

        if value:
            print(f"{indent}FIRST ITEM:")
            pprint(value[0], indent=depth + 4)

    else:
        print(f"{indent}VALUE: {repr(value)[:500]}")


def main():

    connection = Neo4jConnection()

    try:

        if not connection.verify_connection():
            raise RuntimeError("Neo4j connection failed.")

        retriever = FamilyRetriever(connection)

        pipeline = InferencePipeline(
            graph_retriever=retriever
        )

        result = pipeline.run(
            ego_id=EGO_ID,
            target_id=TARGET_ID,
        )

        print("\n" + "=" * 78)
        print("PIPELINE OUTPUT STRUCTURE")
        print("=" * 78)

        inspect_value("ROOT", result)

        if not isinstance(result, dict):
            raise TypeError("Pipeline output bukan dictionary.")

        stages = result.get("stages")

        print("\n" + "=" * 78)
        print("STAGE STRUCTURE")
        print("=" * 78)

        inspect_value("STAGES", stages)

        if isinstance(stages, dict):

            for stage_name, stage_data in stages.items():
                inspect_value(
                    f"STAGE: {stage_name}",
                    stage_data,
                    depth=2,
                )

        print("\n" + "=" * 78)
        print("FINAL RESULT")
        print("=" * 78)

        inspect_value(
            "RESULT",
            result.get("result"),
        )

        print("\n" + "=" * 78)
        print("PROVENANCE")
        print("=" * 78)

        inspect_value(
            "PROVENANCE",
            result.get("provenance"),
        )

        print("\n" + "=" * 78)
        print("SUMMARY")
        print("=" * 78)

        inspect_value(
            "SUMMARY",
            result.get("summary"),
        )

        print("\nINSPECTION COMPLETED")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
