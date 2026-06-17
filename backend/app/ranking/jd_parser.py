from __future__ import annotations

import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any


MUST_HAVE = [
    "python",
    "embeddings",
    "retrieval",
    "ranking",
    "vector search",
    "hybrid search",
    "evaluation",
    "ndcg",
    "mrr",
    "map",
    "a/b testing",
    "production",
]
PREFERRED = [
    "fine-tuning",
    "lora",
    "qlora",
    "learning-to-rank",
    "hr-tech",
    "marketplace",
    "distributed systems",
    "open-source",
]
DISQUALIFIERS = [
    "pure research",
    "langchain wrapper",
    "consulting-only",
    "non-engineering",
    "title-chasing",
    "computer vision only",
    "speech only",
    "robotics only",
]


def read_docx_text(path: Path) -> str:
    try:
        from docx import Document  # type: ignore

        document = Document(str(path))
        return "\n".join(p.text for p in document.paragraphs if p.text.strip())
    except Exception:
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml")
        root = ET.fromstring(xml)
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paragraphs: list[str] = []
        for para in root.findall(".//w:p", ns):
            texts = [node.text or "" for node in para.findall(".//w:t", ns)]
            if texts:
                paragraphs.append("".join(texts))
        return "\n".join(paragraphs)


def read_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return read_docx_text(path)
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader  # type: ignore

            reader = PdfReader(str(path))
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise RuntimeError("PDF parsing requires pypdf installed") from exc
    return path.read_text(encoding="utf-8")


def _sentences_with(text: str, terms: list[str]) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text.replace("\n", " "))
    matches: list[str] = []
    for sentence in sentences:
        lower = sentence.lower()
        if any(term in lower for term in terms):
            clean = re.sub(r"\s+", " ", sentence).strip()
            if clean and clean not in matches:
                matches.append(clean)
        if len(matches) >= 6:
            break
    return matches


def parse_jd(path: Path) -> dict[str, Any]:
    text = read_text(path)
    lower = text.lower()
    role_match = re.search(r"job description:\s*(.+)", text, flags=re.IGNORECASE)
    role_title = role_match.group(1).strip() if role_match else "Senior AI Engineer"

    location_terms = [
        "pune",
        "noida",
        "hyderabad",
        "mumbai",
        "delhi",
        "ncr",
        "india",
        "relocation",
        "hybrid",
    ]
    structured = {
        "role_title": role_title,
        "company_stage": "Series A AI-native talent intelligence platform"
        if "series a" in lower
        else "AI talent platform",
        "must_have_requirements": MUST_HAVE,
        "preferred_requirements": PREFERRED,
        "disqualifiers": DISQUALIFIERS,
        "experience_expectation": "Best fit around 5-9 years, with exceptions for strong evidence.",
        "location_logistics": _sentences_with(text, location_terms)[:4],
        "company_context": _sentences_with(text, ["series a", "founding", "scrappy", "product"])[:5],
        "behavioral_culture_signals": _sentences_with(
            text, ["async", "write", "disagree", "move fast", "job market", "active"]
        )[:5],
        "recruiter_interpretation": (
            "Prioritize production AI engineers who have shipped retrieval, ranking, "
            "search, or recommendation systems to real users; treat keyword-only AI "
            "profiles, pure research, and unreachable candidates as poor matches."
        ),
        "query_text": " ".join(
            [
                role_title,
                "production embeddings retrieval vector search hybrid search ranking recommendation",
                "python evaluation ndcg mrr map a/b testing product engineering startup",
                "Pune Noida India relocate active recruiter response",
            ]
        ),
    }
    return {"source_path": str(path), "raw_text": text, "structured": structured}

