import os, json, tempfile, wave
import numpy as np
import streamlit as st
from io import BytesIO

from pulsescribe.clients.llm_client import OpenAIClient, MockLLMClient
from pulsescribe.clients.stt_client import OpenAIWhisperClient, MockSTTClient
from pulsescribe.scribe import ScribePipeline
from pulsescribe.render import render_gp_letter, render_soap_note
from pulsescribe.export_docx import build_soap_doc, build_gp_letter_doc
from pulsescribe.export_pdf import markdown_to_pdf_bytes
from pulsescribe.diarization import diarize_simple_vad
try:
    from streamlit_webrtc import webrtc_streamer, WebRtcMode, RTCConfiguration
    webrtc_ok = True
except Exception:
    webrtc_ok = False

st.set_page_config(page_title="PulseScribeAI — Ambient AI Scribe", layout="wide")
st.title("PulseScribeAI — Ambient AI Scribe (Prototype)")
st.caption("Demo only. Do not upload real PHI.")

with st.sidebar:
    st.header("Providers")
    llm_choice = st.selectbox("LLM Provider", ["Mock", "OpenAI"])
    stt_choice = st.selectbox("STT Provider", ["Mock", "OpenAI Whisper"])
    model = st.text_input("OpenAI model (for LLM)", value="gpt-4o-mini")
    temperature = st.slider("LLM temperature", 0.0, 1.0, 0.2, 0.1)
    include_codes = st.checkbox("Suggest ICD-10/SNOMED (sample mapping)", value=True)

    st.header("Mic (Beta)")
    use_mic = st.checkbox("Use microphone capture")
    run_btn = st.button("Generate Notes", type="primary")

col1, col2 = st.columns(2)
with col1:
    st.subheader("1) Input")
    audio = st.file_uploader("Upload audio (mp3/wav/m4a) — optional if pasting transcript", type=["mp3", "wav", "m4a"])
    transcript_text = st.text_area("Paste transcript (or leave blank to use STT on audio/mic)", height=160, value="Patient: I've had a cough for 5 days with mild fever.")

    mic_wav_bytes = None
    if use_mic:
        st.info("Mic capture uses WebRTC. If unavailable, install `streamlit-webrtc` and allow mic permission.")
        if webrtc_ok:
            rtc_config = RTCConfiguration({"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]})
            ctx = webrtc_streamer(key="audio", mode=WebRtcMode.SENDONLY, rtc_configuration=rtc_config, audio_receiver_size=256)
            if ctx.audio_receiver:
                frames = ctx.audio_receiver.get_frames(timeout=1)
                # Collect short buffer for demo
                raw_audio = b"".join([f.to_ndarray().tobytes() for f in frames])
                if len(raw_audio) > 0:
                    # Convert to WAV 16k mono
                    arr = b''.join(raw_audio)
                # For demo simplicity, we won't assemble here; a proper impl buffers chunks.
            st.caption("Stop streaming, then click 'Transcribe mic' to snapshot.")
            if st.button("Transcribe mic"):
                st.warning("Mic snapshot demo is simplified; please upload audio for reliable transcription.")

with col2:
    st.subheader("2) Preferences")
    patient_name = st.text_input("Patient name (optional)", value="")
    clinician_name = st.text_input("Clinician name (optional)", value="")
    clinic = st.text_input("Clinic (optional)", value="")
    locale = st.text_input("Locale/Region", value="AU")

if run_btn:
    llm = OpenAIClient(model=model, temperature=temperature) if llm_choice == "OpenAI" else MockLLMClient()
    stt = OpenAIWhisperClient() if stt_choice == "OpenAI Whisper" else MockSTTClient()
    scribe = ScribePipeline(llm=llm, stt=stt)

    if transcript_text.strip():
        transcript = transcript_text.strip()
    elif audio is not None:
        with st.spinner("Transcribing audio..."):
            transcript = scribe.transcribe_audio(audio)
    else:
        st.error("Provide audio or paste transcript.")
        st.stop()

    with st.spinner("Generating structured note..."):
        note = scribe.generate_structured_note(transcript, locale=locale, include_codes=include_codes)

    st.success("Generated!")

    st.subheader("3) Outputs")
    tabs = st.tabs(["JSON", "SOAP Note", "GP Letter"])

    with tabs[0]:
        st.json(note)

    with tabs[1]:
        soap_md = render_soap_note(note, clinician_name=clinician_name, clinic=clinic)
        st.markdown(soap_md)
        st.download_button("Download SOAP.md", data=soap_md, file_name="SOAP_note.md")
        # DOCX
        soap_doc = build_soap_doc(note, clinician_name=clinician_name, clinic=clinic)
        buf = BytesIO(); soap_doc.save(buf); buf.seek(0)
        st.download_button("Download SOAP.docx", data=buf, file_name="SOAP_note.docx")
        # PDF
        pdf_bytes = markdown_to_pdf_bytes(soap_md)
        st.download_button("Download SOAP.pdf", data=pdf_bytes, file_name="SOAP_note.pdf")

    with tabs[2]:
        gp_md = render_gp_letter(note, clinician_name=clinician_name, clinic=clinic, patient_name=patient_name)
        st.markdown(gp_md)
        st.download_button("Download GP_Letter.md", data=gp_md, file_name="GP_letter.md")
        gp_doc = build_gp_letter_doc(note, clinician_name=clinician_name, clinic=clinic, patient_name=patient_name)
        gbuf = BytesIO(); gp_doc.save(gbuf); gbuf.seek(0)
        st.download_button("Download GP_Letter.docx", data=gbuf, file_name="GP_letter.docx")
        pdf_bytes2 = markdown_to_pdf_bytes(gp_md)
        st.download_button("Download GP_Letter.pdf", data=pdf_bytes2, file_name="GP_Letter.pdf")
