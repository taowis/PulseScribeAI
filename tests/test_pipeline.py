from pulsescribe.clients.llm_client import MockLLMClient
from pulsescribe.clients.stt_client import MockSTTClient
from pulsescribe.scribe import ScribePipeline
from pulsescribe.render import render_soap_note, render_gp_letter
from pulsescribe.export_docx import build_soap_doc, build_gp_letter_doc
from pulsescribe.export_pdf import markdown_to_pdf_bytes
from pulsescribe.terminology import icd10_candidates, snomed_candidates

def test_mock_end2end_and_exports():
    llm = MockLLMClient()
    stt = MockSTTClient()
    pipe = ScribePipeline(llm=llm, stt=stt)
    transcript = "Patient has cough and mild fever for 5 days with sore throat."
    note = pipe.generate_structured_note(transcript, include_codes=True)
    assert "assessment" in note
    assert note.get("icd10_codes"), "ICD-10 candidates should be present"
    soap_md = render_soap_note(note)
    gp_md = render_gp_letter(note)
    assert "SOAP Note" in soap_md
    assert "Referral Letter" in gp_md
    # DOCX build
    _ = build_soap_doc(note)
    _ = build_gp_letter_doc(note)
    # PDF bytes
    assert isinstance(markdown_to_pdf_bytes(soap_md), bytes)

def test_terminology_samples():
    text = "Sore throat with cough and fever."
    assert icd10_candidates(text)
    assert snomed_candidates(text)
