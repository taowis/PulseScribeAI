from __future__ import annotations
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_LEFT
from reportlab.lib import utils
from reportlab.lib.styles import ParagraphStyle
from io import BytesIO
import re

def markdown_to_pdf_bytes(md_text: str) -> bytes:
    # very tiny MD -> PDF: handle headings (#) and bullets (- )
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    body = []
    bullet_items = []

    def flush_bullets():
        nonlocal bullet_items
        if bullet_items:
            body.append(ListFlowable([ListItem(Paragraph(item, styles["Normal"])) for item in bullet_items], bulletType='bullet'))
            bullet_items = []

    for line in md_text.splitlines():
        if line.startswith("# "):
            flush_bullets()
            body.append(Paragraph(f"<b>{line[2:].strip()}</b>", styles["Title"]))
            body.append(Spacer(1, 6))
        elif line.startswith("## "):
            flush_bullets()
            body.append(Paragraph(f"<b>{line[3:].strip()}</b>", styles["Heading2"]))
        elif line.startswith("- "):
            bullet_items.append(line[2:].strip())
        elif line.strip() == "":
            flush_bullets()
            body.append(Spacer(1, 6))
        else:
            flush_bullets()
            body.append(Paragraph(line, styles["Normal"]))
    flush_bullets()
    doc.build(body)
    buf.seek(0)
    return buf.read()
