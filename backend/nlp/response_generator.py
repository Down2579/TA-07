
"""
TuturIn Response Generator
Version: 1.1.0

Responsible for generating natural-language responses
from authoritative Rule Engine inference results.

Qwen is used only for verbalization.
The Rule Engine remains the authority for kinship terms.

Features:
- Authoritative term preservation.
- Exact detail preservation.
- One strict retry for detail mismatch.
- Candidate term rejection.
- Deterministic fallback.
- Response validation and generation metadata.
"""

from __future__ import annotations

import json
import logging

from typing import Any, Dict, List, Optional

from nlp.ollama_client import OllamaClient, OllamaClientError


logger = logging.getLogger(__name__)


class ResponseGenerationError(Exception):
    """Raised when response generation cannot be completed."""


class ResponseGenerator:

    VERSION = "4.0.0"

    GENERATABLE_STATUSES = {
        "MATCH_FOUND",
        "PROVISIONAL_MATCH",
    }

    MAX_RETRY_ATTEMPTS = 2

    def __init__(
        self,
        ollama_client: OllamaClient,
    ):
        if ollama_client is None:
            raise ValueError("ollama_client tidak boleh None.")

        self.ollama_client = ollama_client

    # =========================================================
    # RESULT EXTRACTION
    # =========================================================

    @staticmethod
    def _as_dict(value: Any) -> Dict[str, Any]:
        return value if isinstance(value, dict) else {}

    def _extract_pair_result(
        self,
        inference_result: Dict[str, Any],
    ) -> Dict[str, Any]:

        """
        Extract the authoritative pair result from
        the existing InferencePipeline output.
        """

        candidates = [
            inference_result.get("pair_result"),
            inference_result.get("result"),
        ]

        inference = self._as_dict(
            inference_result.get("inference")
        )

        candidates.extend([
            inference.get("pair_result"),
            inference.get("result"),
        ])

        results = inference.get("results")

        if isinstance(results, list) and results:
            candidates.append(results[0])

        results = inference_result.get("results")

        if isinstance(results, list) and results:
            candidates.append(results[0])

        for candidate in candidates:
            if isinstance(candidate, dict):
                if (
                    "selected_term_name" in candidate
                    or "selected_term" in candidate
                    or "status" in candidate
                ):
                    return candidate

        if inference:
            return inference

        return inference_result

    def _extract_status(
        self,
        inference_result: Dict[str, Any],
        pair_result: Dict[str, Any],
    ) -> str:

        status = pair_result.get("status")

        if status:
            return str(status).upper()

        inference = self._as_dict(
            inference_result.get("inference")
        )

        status = (
            inference.get("status")
            or inference_result.get("status")
            or "UNKNOWN"
        )

        return str(status).upper()

    # =========================================================
    # DATA NORMALIZATION
    # =========================================================

    @staticmethod
    def _clean_text(value: Any) -> str:
        if not isinstance(value, str):
            return ""

        return " ".join(value.split()).strip()

    def _extract_term_data(
        self,
        pair_result: Dict[str, Any],
    ) -> Dict[str, str]:

        selected_term_id = self._clean_text(
            pair_result.get("selected_term_id")
            or pair_result.get("selected_term")
        )

        selected_term_name = self._clean_text(
            pair_result.get("selected_term_name")
        )

        selected_term_detail = self._clean_text(
            pair_result.get("selected_term_detail")
        )

        master_data = self._as_dict(
            pair_result.get("selected_term_master_data")
        )

        if not selected_term_name:
            selected_term_name = self._clean_text(
                master_data.get("term_name")
            )

        if not selected_term_detail:
            selected_term_detail = self._clean_text(
                master_data.get("term_detail")
                or master_data.get("description")
                or master_data.get("detail")
            )

        return {
            "term_id": selected_term_id,
            "term_name": selected_term_name,
            "term_detail": selected_term_detail,
        }

    # =========================================================
    # DETERMINISTIC RESPONSE
    # =========================================================

    def _fallback_response(
        self,
        status: str,
        term_data: Optional[Dict[str, str]] = None,
    ) -> str:

        term_data = term_data or {}

        term_name = term_data.get("term_name", "")
        term_detail = term_data.get("term_detail", "")

        if status == "MATCH_FOUND":

            if term_name and term_detail:
                return (
                    f"Hubungan tersebut menggunakan istilah "
                    f"{term_name}. {term_detail}"
                )

            if term_name:
                return (
                    f"Istilah partuturan yang ditemukan adalah "
                    f"{term_name}."
                )

            return (
                "Hubungan kekerabatan berhasil ditemukan, "
                "tetapi informasi istilah belum lengkap."
            )

        if status == "PROVISIONAL_MATCH":

            if term_name and term_detail:
                return (
                    f"Temuan sementara menunjukkan istilah "
                    f"{term_name}. {term_detail} "
                    "Hasil ini masih memerlukan konfirmasi."
                )

            return (
                "Sistem menemukan kecocokan sementara. "
                "Hasil ini masih memerlukan konfirmasi."
            )

        if status == "AMBIGUOUS":
            return (
                "Hubungan kekerabatan memiliki beberapa "
                "kemungkinan istilah. Diperlukan informasi "
                "tambahan untuk menentukan istilah yang tepat."
            )

        if status == "INCOMPLETE":
            return (
                "Jalur hubungan yang tersedia belum dapat dipetakan dengan "
                "aturan partuturan yang terverifikasi. "
                "Periksa data silsilah atau jenis relasi yang belum didukung."
            )

        if status == "UNVERIFIED_KINSHIP":
            return (
                "Marga yang sama dapat menghasilkan kemungkinan istilah, "
                "tetapi silsilah belum diverifikasi. Diperlukan informasi "
                "hubungan orang tua, saudara, atau garis keturunan."
            )

        if status == "NO_GRAPH_FACTS":
            return "Belum ditemukan jalur silsilah dalam cakupan penelusuran."

        if status == "NO_MATCH":
            return (
                "Tidak ditemukan istilah partuturan yang "
                "sesuai dengan fakta hubungan yang tersedia."
            )

        if status == "RULES_NOT_ELIGIBLE":
            return (
                "Fakta hubungan yang tersedia belum memenuhi "
                "persyaratan aturan partuturan yang terdaftar."
            )

        if status == "INVALID_INPUT":
            return (
                "Data masukan tidak valid sehingga "
                "hubungan kekerabatan tidak dapat diproses."
            )

        return (
            "Sistem belum dapat menghasilkan jawaban "
            "berdasarkan hasil inferensi yang tersedia."
        )

    # =========================================================
    # CANDIDATE EXTRACTION
    # =========================================================

    def _extract_candidate_names(
        self,
        pair_result: Dict[str, Any],
        selected_term_name: str,
    ) -> List[str]:

        candidates = pair_result.get("candidates", [])

        if not isinstance(candidates, list):
            return []

        candidate_names = []

        for candidate in candidates:

            if not isinstance(candidate, dict):
                continue

            candidate_name = self._clean_text(
                candidate.get("term_name")
                or candidate.get("selected_term_name")
            )

            if not candidate_name:
                continue

            if candidate_name.casefold() == selected_term_name.casefold():
                continue

            if candidate_name not in candidate_names:
                candidate_names.append(candidate_name)

        return candidate_names

    # =========================================================
    # QWEN PROMPT
    # =========================================================

    def _build_messages(
        self,
        question: str,
        status: str,
        term_data: Dict[str, str],
        retry: bool = False,
    ) -> List[Dict[str, str]]:

        system_prompt = """
Kamu adalah komponen verbalization untuk sistem TuturIn.

TUGAS:
Susun jawaban bahasa Indonesia yang singkat, jelas,
dan natural berdasarkan hasil inferensi yang diberikan.

SUMBER KEBENARAN:
Hasil Rule Engine merupakan satu-satunya sumber kebenaran
untuk istilah dan detail hubungan kekerabatan.

ATURAN MUTLAK:

1. DILARANG menentukan ulang hubungan kekerabatan.
2. DILARANG mengganti istilah partuturan.
3. DILARANG membuat istilah atau fakta baru.
4. Nama istilah harus disalin persis dari term_name.
5. Detail harus disalin persis dari term_detail.
6. Jangan memparafrasekan, meringkas, menerjemahkan,
   atau mengubah detail otoritatif.
7. Jangan menambahkan penjelasan budaya yang tidak tersedia.
8. Jangan menyebutkan istilah kandidat lain.
9. Jangan menyatakan hasil sementara sebagai hasil pasti.
10. Maksimal dua kalimat.
11. Keluarkan JSON valid dengan satu properti bernama answer.

PENTING:
Nilai term_name dan term_detail adalah data otoritatif.
Perlakukan keduanya sebagai teks yang harus dipertahankan,
bukan sebagai informasi yang boleh ditafsirkan ulang.

Susun jawaban dengan bahasa yang natural,
tetapi pertahankan term_name dan term_detail secara verbatim.
"""

        if retry:
            system_prompt += """

INSTRUKSI RETRY:

Jawaban sebelumnya tidak memenuhi validasi sistem.

Kali ini, salin term_name dan term_detail secara langsung.
Jangan mengubah satu kata pun pada kedua nilai tersebut.

Pastikan seluruh isi term_detail muncul secara utuh
di dalam properti answer.
Jangan mengganti detail dengan kalimat yang memiliki
makna serupa.
"""

        user_data = {
            "question": question,
            "inference_status": status,
            "authoritative_result": {
                "term_id": term_data.get("term_id", ""),
                "term_name": term_data.get("term_name", ""),
                "term_detail": term_data.get("term_detail", ""),
            },
            "instruction": (
                "Buat jawaban maksimal dua kalimat. "
                "Salin term_name dan term_detail secara persis. "
                "Jangan mengubah atau menghilangkan detail."
            ),
        }

        return [
            {
                "role": "system",
                "content": system_prompt.strip(),
            },
            {
                "role": "user",
                "content": json.dumps(
                    user_data,
                    ensure_ascii=False,
                ),
            },
        ]

    # =========================================================
    # RESPONSE VALIDATION
    # =========================================================

    def _validate_generated_answer(
        self,
        answer: str,
        term_data: Dict[str, str],
        pair_result: Dict[str, Any],
    ) -> Dict[str, Any]:

        answer = self._clean_text(answer)

        if not answer:
            return {
                "valid": False,
                "reason": "EMPTY_RESPONSE",
            }

        term_name = term_data.get("term_name", "")
        term_detail = term_data.get("term_detail", "")

        if not term_name:
            return {
                "valid": False,
                "reason": "MISSING_AUTHORITATIVE_TERM",
            }

        if term_name.casefold() not in answer.casefold():
            return {
                "valid": False,
                "reason": "AUTHORITATIVE_TERM_NOT_PRESERVED",
            }

        if term_detail and (
            term_detail.casefold() not in answer.casefold()
        ):
            return {
                "valid": False,
                "reason": "AUTHORITATIVE_DETAIL_NOT_PRESERVED",
            }

        candidate_names = self._extract_candidate_names(
            pair_result=pair_result,
            selected_term_name=term_name,
        )

        for candidate_name in candidate_names:

            if candidate_name.casefold() in answer.casefold():
                return {
                    "valid": False,
                    "reason": "UNSELECTED_CANDIDATE_MENTIONED",
                    "candidate": candidate_name,
                }

        return {
            "valid": True,
            "reason": "VALIDATED",
        }

    # =========================================================
    # OLLAMA REQUEST
    # =========================================================

    def _request_answer(
        self,
        question: str,
        status: str,
        term_data: Dict[str, str],
        retry: bool = False,
    ) -> Dict[str, Any]:

        messages = self._build_messages(
            question=question,
            status=status,
            term_data=term_data,
            retry=retry,
        )

        response = self.ollama_client.chat(
            messages=messages,
            format="json",
            temperature=0.0 if retry else 0.1,
            top_p=0.9,
            think=False,
        )

        if not isinstance(response, dict):
            raise ResponseGenerationError(
                "Respons Ollama tidak valid."
            )

        if not response.get("success"):
            raise ResponseGenerationError(
                "Ollama gagal menghasilkan jawaban."
            )

        content = response.get("content", "")

        if not isinstance(content, str) or not content.strip():
            raise ResponseGenerationError(
                "Konten jawaban Ollama kosong."
            )

        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ResponseGenerationError(
                "Format JSON jawaban tidak valid."
            ) from exc

        if not isinstance(parsed, dict):
            raise ResponseGenerationError(
                "Format JSON jawaban tidak valid."
            )

        answer = parsed.get("answer")

        if not isinstance(answer, str):
            raise ResponseGenerationError(
                "Properti answer tidak ditemukan."
            )

        return {
            "answer": self._clean_text(answer),
            "model": response.get("model"),
            "response": response,
        }

    # =========================================================
    # MAIN GENERATION
    # =========================================================

    @staticmethod
    def reverse_label(target_id, name):
        return name if isinstance(name, str) and name.strip() else f"Nama tidak tersedia ({target_id})"

    @staticmethod
    def reverse_summary(result, ego, term, names=None):
        rows = result["verified_candidates"]
        if (result["ego_id"] != ego["id"] or result["requested_term_id"] != term["term_id"]
                or result["verified_count"] != len(rows) or any(
                    row["verification_status"] != "VERIFIED" or row["inferred_term_id"] != term["term_id"]
                    for row in rows)):
            raise ValueError("Hasil verifier tidak sesuai dengan permintaan.")
        uncertain = sum(len(result[k + "_candidates"]) for k in
                        ("incomplete", "ambiguous", "failed", "unresolved"))
        if len(rows) + uncertain + len(result["term_mismatch_candidates"]) != result["candidate_count"]:
            raise ValueError("Jumlah kandidat tidak konsisten.")
        complete = result["discovery_complete"] and result["verification_complete"] and not uncertain
        if result["overall_status"] != ("COMPLETED" if complete else "PARTIAL"):
            raise ValueError("Status kelengkapan verifier tidak konsisten.")
        summary = (f"Dari {result['candidate_count']} kandidat yang diperiksa untuk {ego['name']}, "
                   f"{len(rows)} orang terverifikasi sebagai {term['term_name']}.")
        if not complete:
            summary += f" Daftar belum lengkap. {uncertain} kandidat yang diperiksa belum dapat dipastikan."
            if not result["discovery_complete"]:
                summary += " Pencarian kandidat juga belum lengkap."
        names = names or {}
        lines = [summary]
        if rows:
            lines.extend(["", "Daftar orang yang terverifikasi:"])
            for number, row in enumerate(rows, start=1):
                target = row["target_id"]
                lines.append(f"{number}. {ResponseGenerator.reverse_label(target, names.get(target))}")
        discovery = "selesai" if result["discovery_complete"] else "belum lengkap"
        verification = "selesai" if result["verification_complete"] else "belum lengkap"
        lines.extend(["", "Status pemeriksaan:",
                      f"- Kandidat diperiksa: {result['candidate_count']}",
                      f"- Terverifikasi sebagai {term['term_name']}: {len(rows)}",
                      f"- Belum dapat dipastikan: {uncertain}",
                      f"- Terverifikasi dengan istilah lain: {len(result['term_mismatch_candidates'])}",
                      f"- Penemuan kandidat dalam jangkauan pencarian: {discovery}",
                      f"- Verifikasi kandidat: {verification} ({result['overall_status']})"])
        answer = "\n".join(lines)
        return summary, answer

    def generate(
        self,
        inference_result: Dict[str, Any],
        question: str = "",
    ) -> Dict[str, Any]:

        if not isinstance(inference_result, dict):
            raise ValueError(
                "inference_result harus berupa dictionary."
            )

        question = self._clean_text(question)

        pair_result = self._extract_pair_result(
            inference_result
        )

        status = self._extract_status(
            inference_result,
            pair_result,
        )

        term_data = self._extract_term_data(
            pair_result
        )

        base_result = {
            "success": True,
            "generator": "ResponseGenerator",
            "version": self.VERSION,
            "inference_status": status,
            "term_id": term_data["term_id"],
            "term_name": term_data["term_name"],
            "term_detail": term_data["term_detail"],
            "answer": "",
            "source": "DETERMINISTIC",
            "model": None,
            "validation": None,
            "fallback_used": False,
            "attempts": 0,
        }

        # -----------------------------------------------------
        # UNRESOLVED STATUS
        # -----------------------------------------------------

        if status not in self.GENERATABLE_STATUSES:

            base_result["answer"] = self._fallback_response(
                status,
                term_data,
            )

            base_result["validation"] = {
                "valid": True,
                "reason": "DETERMINISTIC_STATUS_RESPONSE",
            }

            return base_result

        # -----------------------------------------------------
        # MISSING AUTHORITATIVE TERM
        # -----------------------------------------------------

        if not term_data["term_name"]:

            base_result["answer"] = self._fallback_response(
                status,
                term_data,
            )

            base_result["validation"] = {
                "valid": False,
                "reason": "MISSING_SELECTED_TERM",
            }

            base_result["fallback_used"] = True

            return base_result

        # Jawaban faktual adalah proyeksi deterministik dari hasil rule engine.
        # Ollama tetap digunakan untuk membaca pertanyaan, bukan memilih
        # istilah baru ketika pertanyaan diparafrasekan.
        alternatives = self._as_dict(inference_result.get("result")).get(
            "alternative_terms", pair_result.get("alternative_terms", [])
        )
        if not isinstance(alternatives, list):
            alternatives = []
        answer = self._fallback_response(status, term_data)
        alternative_names = [
            x.get("term_name") for x in alternatives
            if isinstance(x, dict) and x.get("term_name")
        ]
        if alternative_names:
            answer += " Istilah umum/alternatif: " + ", ".join(alternative_names) + "."
        base_result["answer"] = answer
        base_result["validation"] = {
            "valid": True,
            "reason": "DETERMINISTIC_AUTHORITATIVE_RESPONSE",
        }
        return base_result

