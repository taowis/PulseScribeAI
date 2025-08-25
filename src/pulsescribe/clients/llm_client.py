from __future__ import annotations
from typing import Dict, Any
import os, json

class LLMClient:
    def generate(self, system: str, user: str, **kwargs) -> str: ...
class MockLLMClient(LLMClient):
    def generate(self, system: str, user: str, **kwargs) -> str:
        return json.dumps({
            "chief_complaint": "Cough and mild fever for 5 days",
            "history_of_present_illness": "Productive cough, low-grade fever 37.8C, no chest pain, no shortness of breath.",
            "review_of_systems": "Negative except as noted.",
            "examination": "Vitals stable; chest clear.",
            "assessment": ["Acute upper respiratory infection"],
            "plan": ["Rest", "Hydration", "Paracetamol PRN", "Return if worse or >7 days"],
            "follow_up_tasks": ["Check symptoms in 48 hours"],
            "icd10_codes": [{"code": "J06.9", "desc": "Acute upper respiratory infection, unspecified"}]
        })

class OpenAIClient(LLMClient):
    def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.2):
        self.model = model; self.temperature = temperature
        try:
            import openai  # noqa: F401
            self._ok = True
        except Exception:
            self._ok = False
    def generate(self, system: str, user: str, **kwargs) -> str:
        if not self._ok:
            raise RuntimeError("openai package not installed. `pip install openai` or use Mock provider.")
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY not set.")
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        resp = client.chat.completions.create(
            model=self.model, temperature=self.temperature,
            messages=[{"role":"system","content":system},{"role":"user","content":user}],
            response_format={"type":"json_object"}
        )
        return resp.choices[0].message.content
