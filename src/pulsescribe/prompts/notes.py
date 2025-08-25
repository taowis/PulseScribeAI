SYSTEM = (
    "You are a clinical documentation assistant. Extract structured medical notes "
    "from transcripts. Return strict JSON with keys: chief_complaint, "
    "history_of_present_illness, review_of_systems, examination, assessment (list), "
    "plan (list), follow_up_tasks (list), icd10_codes (list of {code, desc}). "
    "Use succinct, clinician-ready language. If unsure, leave field empty."
)
def build_user_prompt(transcript: str, locale: str = "AU", include_codes: bool = True) -> str:
    return f"""
Transcript:
{transcript}

Locale/Region: {locale}
Requirements:
- Extract fields (see system message).
- Write concise medical prose.
- Assessment with likely differential diagnoses.
- Plan with actionable steps.
- Follow_up_tasks as short todo items.
- {'Include' if include_codes else 'Do not include'} ICD-10 code suggestions (best effort).
Return JSON only.
"""
