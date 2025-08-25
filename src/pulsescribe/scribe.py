from __future__ import annotations
from typing import BinaryIO, Dict, Any
import json
from .clients.llm_client import LLMClient
from .clients.stt_client import STTClient
from .prompts.notes import SYSTEM, build_user_prompt
from .terminology import icd10_candidates, snomed_candidates

class ScribePipeline:
    def __init__(self, llm: LLMClient, stt: STTClient):
        self.llm = llm; self.stt = stt
    def transcribe_audio(self, audio_file: BinaryIO) -> str:
        return self.stt.transcribe(audio_file)
    def generate_structured_note(self, transcript: str, locale: str = "AU", include_codes: bool = True) -> Dict[str, Any]:
        user_prompt = build_user_prompt(transcript, locale=locale, include_codes=include_codes)
        raw = self.llm.generate(system=SYSTEM, user=user_prompt)
        try:
            data = json.loads(raw)
        except Exception:
            data = {"free_text": raw}
        if include_codes:
            # if model didn't return codes, use local terminology samples
            if not data.get("icd10_codes"):
                data["icd10_codes"] = icd10_candidates(transcript, top_k=3)
            # attach snomed candidates for reference (non-rendered default)
            data["snomed_candidates"] = snomed_candidates(transcript, top_k=3)
        return data
