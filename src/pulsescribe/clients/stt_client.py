from __future__ import annotations
from typing import BinaryIO
import os
class STTClient:
    def transcribe(self, audio_file: BinaryIO) -> str: ...
class MockSTTClient(STTClient):
    def transcribe(self, audio_file: BinaryIO) -> str:
        return "Patient: Sore throat and fever for 2 days. Clinician: Any allergies? Patient: None."
class OpenAIWhisperClient(STTClient):
    def transcribe(self, audio_file: BinaryIO) -> str:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY not set for Whisper.")
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        audio_file.seek(0); raw = audio_file.read()
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".m4a", delete=False) as tmp:
            tmp.write(raw); path = tmp.name
        with open(path, "rb") as f:
            tr = client.audio.transcriptions.create(model="whisper-1", file=f)
        return tr.text
