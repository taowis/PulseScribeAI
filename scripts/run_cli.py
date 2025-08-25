import os, json, argparse, pathlib
from pulsescribe.clients.llm_client import OpenAIClient, MockLLMClient
from pulsescribe.clients.stt_client import MockSTTClient
from pulsescribe.scribe import ScribePipeline
from pulsescribe.render import render_soap_note, render_gp_letter
from pulsescribe.export_docx import build_soap_doc, build_gp_letter_doc
from pulsescribe.export_pdf import markdown_to_pdf_bytes

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, help="Transcript .txt file")
    ap.add_argument("--out", default="out", help="Output dir")
    ap.add_argument("--provider", default="mock", choices=["mock","openai"])
    ap.add_argument("--model", default="gpt-4o-mini")
    ap.add_argument("--locale", default="AU")
    ap.add_argument("--include-codes", action="store_true")
    ap.add_argument("--export-docx", action="store_true")
    ap.add_argument("--export-pdf", action="store_true")
    args = ap.parse_args()

    llm = MockLLMClient() if args.provider == "mock" else OpenAIClient(model=args.model)
    pipe = ScribePipeline(llm=llm, stt=MockSTTClient())

    text = pathlib.Path(args.input).read_text()
    note = pipe.generate_structured_note(text, locale=args.locale, include_codes=args.include_codes)

    outdir = pathlib.Path(args.out); outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "note.json").write_text(json.dumps(note, indent=2))

    soap_md = render_soap_note(note); (outdir / "SOAP_note.md").write_text(soap_md)
    gp_md = render_gp_letter(note); (outdir / "GP_letter.md").write_text(gp_md)

    if args.export_docx:
        soap_doc = build_soap_doc(note); soap_doc.save(outdir / "SOAP_note.docx")
        gp_doc = build_gp_letter_doc(note); gp_doc.save(outdir / "GP_letter.docx")

    if args.export_pdf:
        (outdir / "SOAP_note.pdf").write_bytes(markdown_to_pdf_bytes(soap_md))
        (outdir / "GP_Letter.pdf").write_bytes(markdown_to_pdf_bytes(gp_md))

    print(f"Wrote outputs under {outdir}")

if __name__ == "__main__":
    main()
