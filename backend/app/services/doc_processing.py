from pathlib import Path
from typing import List

import docx2txt
from pypdf import PdfReader


def load_text_from_path(path: Path) -> str:
	suffix = path.suffix.lower()
	if suffix == ".pdf":
		return _load_pdf(path)
	if suffix in (".doc", ".docx"):
		return _load_docx(path)
	# Fallback: treat as plain text
	return path.read_text(encoding="utf-8", errors="ignore")


def _load_pdf(path: Path) -> str:
	try:
		reader = PdfReader(str(path))
	except Exception:
		return ""
	texts = []
	for page in getattr(reader, "pages", []):
		try:
			texts.append(page.extract_text() or "")
		except Exception:
			continue
	return "\n".join(texts)


def _load_docx(path: Path) -> str:
	try:
		content = docx2txt.process(str(path))
		return content or ""
	except Exception:
		return ""


def split_text(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
	if not text:
		return []
	chunks: List[str] = []
	start = 0
	length = len(text)
	while start < length:
		end = min(start + chunk_size, length)
		chunks.append(text[start:end])
		start = end - overlap
		if start < 0:
			start = 0
	return chunks 