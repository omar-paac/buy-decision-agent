"""The RAG corpus: buy notes (one chunk each) and the purchasing SOP (one chunk per numbered section)."""

import re

from app.rules import DATA, load


def sop_chunks():
    text = (DATA / "sop.md").read_text(encoding="utf-8")
    chunks = []
    for m in re.finditer(r"^### (\d+\.\d+) (.+?)\n(.+?)(?=\n#|\Z)", text, re.M | re.S):
        number, title, body = m.groups()
        chunks.append({"id": f"SOP-{number}", "source": "sop", "title": title, "text": f"{title}. {body.strip()}"})
    return chunks


def note_chunks():
    return [{"id": n["note_id"], "source": "buy_note", "title": f'{n["req"]} {n["part_number"]}',
             "text": f'{n["written_on"]}, {n["req"]}, {n["part_number"]}, {n["vendor"] or "no vendor"}: {n["text"]}'}
            for n in load("buy_notes")]


def load_corpus():
    return sop_chunks() + note_chunks()
