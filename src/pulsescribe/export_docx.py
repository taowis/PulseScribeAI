from __future__ import annotations
from typing import Dict, Any
from docx import Document

def _add_paragraph(doc: Document, label: str, value: str):
    p = doc.add_paragraph()
    run = p.add_run(f"{label}: "); run.bold = True
    p.add_run(value or "")

def build_soap_doc(note: Dict[str, Any], clinician_name: str = "", clinic: str = "") -> Document:
    d = Document()
    d.add_heading("SOAP Note", 0)
    _add_paragraph(d, "Chief complaint", note.get("chief_complaint",""))
    _add_paragraph(d, "HPI", note.get("history_of_present_illness",""))
    _add_paragraph(d, "ROS", note.get("review_of_systems",""))
    _add_paragraph(d, "Exam", note.get("examination",""))
    d.add_paragraph("Assessment:")
    for a in note.get("assessment",[]) or []:
        d.add_paragraph(f"- {a}")
    d.add_paragraph("Plan:")
    for p in note.get("plan",[]) or []:
        d.add_paragraph(f"- {p}")
    d.add_paragraph("Follow-up / Tasks:")
    for t in note.get("follow_up_tasks",[]) or []:
        d.add_paragraph(f"- {t}")
    codes = note.get("icd10_codes",[]) or []
    if codes:
        d.add_paragraph("Codes (demo):")
        for c in codes:
            d.add_paragraph(f"- {c.get('code','')} — {c.get('desc','')}")
    d.add_paragraph(f"Clinician: {clinician_name or ''} | Clinic: {clinic or ''}")
    return d

def build_gp_letter_doc(note: Dict[str, Any], clinician_name: str = "", clinic: str = "", patient_name: str = "") -> Document:
    d = Document()
    d.add_heading("Referral Letter (GP)", 0)
    _add_paragraph(d, "Patient", patient_name or "N/A")
    _add_paragraph(d, "Referring Clinician", f"{clinician_name or 'N/A'} ({clinic or ''})")
    d.add_paragraph("Reason for referral / Chief complaint"); d.add_paragraph(note.get("chief_complaint",""))
    d.add_paragraph("History of Present Illness"); d.add_paragraph(note.get("history_of_present_illness",""))
    d.add_paragraph("Examination"); d.add_paragraph(note.get("examination",""))
    d.add_paragraph("Impression / Assessment")
    for a in note.get("assessment",[]) or []:
        d.add_paragraph(f"- {a}")
    d.add_paragraph("Plan / Recommendations")
    for p in note.get("plan",[]) or []:
        d.add_paragraph(f"- {p}")
    d.add_paragraph("Follow-up")
    for t in note.get("follow_up_tasks",[]) or []:
        d.add_paragraph(f"- {t}")
    codes = note.get("icd10_codes",[]) or []
    if codes:
        d.add_paragraph("Coding (demo)")
        for c in codes:
            d.add_paragraph(f"- {c.get('code','')} — {c.get('desc','')}")
    return d
