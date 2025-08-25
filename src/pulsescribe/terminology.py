from __future__ import annotations
import csv, os, json, time, re
from typing import List, Dict

BASE = os.path.dirname(os.path.dirname(__file__))
TERMIN_DIR = os.path.join(BASE, "terminology")
AUDIT_DIR = os.path.join(os.path.dirname(BASE), "logs")
os.makedirs(AUDIT_DIR, exist_ok=True)
AUDIT_FILE = os.path.join(AUDIT_DIR, "terminology_audit.jsonl")

def _load_csv(path: str) -> List[Dict[str,str]]:
    out = []
    with open(path, newline='', encoding='utf-8') as f:
        r = csv.DictReader(f)
        for row in r:
            out.append({k:(v or "") for k,v in row.items()})
    return out

def _audit(event: Dict):
    event["ts"] = time.time()
    with open(AUDIT_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")

def candidates_from_keywords(text: str, rows: List[Dict[str,str]], top_k: int = 5) -> List[Dict[str,str]]:
    text_l = text.lower()
    scored = []
    for r in rows:
        kws = [k.strip().lower() for k in r.get("keywords","").split("|") if k.strip()]
        score = sum(1 for k in kws if k in text_l)
        if score > 0:
            r2 = dict(r); r2["_score"]=score
            scored.append(r2)
    scored.sort(key=lambda x: (-x["_score"], x.get("code","")))
    return scored[:top_k]

def icd10_candidates(text: str, top_k: int = 5) -> List[Dict[str,str]]:
    path = os.path.join(TERMIN_DIR, "icd10_sample.csv")
    rows = _load_csv(path)
    cands = candidates_from_keywords(text, rows, top_k=top_k)
    _audit({"type":"icd10_lookup","query":text,"results":cands})
    return [{"code":c["code"], "desc":c["term"]} for c in cands]

def snomed_candidates(text: str, top_k: int = 5) -> List[Dict[str,str]]:
    path = os.path.join(TERMIN_DIR, "snomed_sample.csv")
    rows = _load_csv(path)
    cands = candidates_from_keywords(text, rows, top_k=top_k)
    _audit({"type":"snomed_lookup","query":text,"results":cands})
    return [{"code":c["code"], "term":c["term"]} for c in cands]
