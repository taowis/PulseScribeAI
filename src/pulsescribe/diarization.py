from __future__ import annotations
import webrtcvad, wave, io, struct
from typing import List, Dict

def _frame_generator(audio_bytes: bytes, sample_rate=16000, frame_duration_ms=30):
    n = int(sample_rate * (frame_duration_ms / 1000.0) * 2)  # 16-bit mono => 2 bytes/sample
    for i in range(0, len(audio_bytes), n):
        yield audio_bytes[i:i+n]

def diarize_simple_vad(wav_bytes: bytes, sample_rate: int = 16000, aggressiveness: int = 2) -> List[Dict]:
    """Naive VAD segmentation and alternating speaker labels.
    Returns: list of {start_ms, end_ms, speaker}
    """
    vad = webrtcvad.Vad(int(aggressiveness))
    frames = list(_frame_generator(wav_bytes, sample_rate=sample_rate, frame_duration_ms=30))
    segs = []
    in_speech = False; start = 0; idx = 0
    for i,fr in enumerate(frames):
        is_speech = len(fr)==0 or vad.is_speech(fr, sample_rate)
        t_ms = i*30
        if is_speech and not in_speech:
            in_speech = True; start = t_ms
        elif not is_speech and in_speech:
            in_speech = False
            segs.append({"start_ms": start, "end_ms": t_ms, "speaker": f"spk{1 + (len(segs)%2)}"})
    if in_speech:
        t_ms = len(frames)*30
        segs.append({"start_ms": start, "end_ms": t_ms, "speaker": f"spk{1 + (len(segs)%2)}"})
    return segs
