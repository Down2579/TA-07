"""Status presentation shared by the two TuturIn CLI entry points."""


def display_status(result):
    print("\n[STATUS]")
    print("Status percakapan:", result.get("status", "UNKNOWN"))
    inference = result.get("inference")
    if not isinstance(inference, dict) or not inference.get("status"):
        return

    status = inference["status"]
    print("Status inferensi:", status)
    decision = inference.get("result") or {}
    if status in {"MATCH_FOUND", "PROVISIONAL_MATCH"} and decision.get("selected_term_id"):
        label = "Istilah sementara" if status == "PROVISIONAL_MATCH" else "Istilah terpilih"
        print(f"{label}:", decision.get("selected_term_name") or decision["selected_term_id"])
