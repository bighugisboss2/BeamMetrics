from typing import List, Dict, Any
from .llm import LLMClient


def postprocess_summary(summary_text: str, summary_type: str) -> Dict[str, Any]:
	materials = []
	methods = []
	# Extremely simple heuristic entity extraction from summary text
	for line in summary_text.splitlines():
		lower = line.lower()
		if any(k in lower for k in ["material", "product", "concrete", "steel", "wood", "paint", "supplier"]):
			materials.append({"name": line.strip("- "), "type": "material", "attributes": {}})
		if any(k in lower for k in ["method", "procedure", "install", "apply", "execution", "step"]):
			methods.append({"name": line.strip("- "), "type": "method", "attributes": {}})

	graph = {
		"nodes": [{"id": f"m{i}", "label": m["name"], "group": "material"} for i, m in enumerate(materials)]
				+ [{"id": f"p{i}", "label": p["name"], "group": "method"} for i, p in enumerate(methods)],
		"links": [],
	}

	tables = {
		"materials": materials,
		"methods": methods,
	}

	entities = materials + methods
	# Limit entities for safety
	if len(entities) > 200:
		entities = entities[:200]
	graph["nodes"] = graph["nodes"][:200]
	return {"entities": entities, "visualization": {"graph": graph, "tables": tables}}


def _cap_chunks(chunks: List[str], max_chars: int = 8000, max_chunks: int = 8) -> List[str]:
	selected: List[str] = []
	total = 0
	for ch in chunks[:max_chunks]:
		if total + len(ch) > max_chars:
			break
		selected.append(ch)
		total += len(ch)
	return selected


def run_summarization(chunks: List[str], summary_type: str, extra_prompt: str | None) -> Dict[str, Any]:
	llm = LLMClient()
	if not chunks:
		summary_text = "No extractable text found in the uploaded documents."
		processed = postprocess_summary(summary_text, summary_type)
		return {"summary_text": summary_text, **processed}

	limited = _cap_chunks(chunks)
	summary_text = llm.summarize(limited, summary_type, extra_prompt)
	# Trim summary text for safety
	if len(summary_text) > 4000:
		summary_text = summary_text[:4000] + "\n\n[truncated]"
	processed = postprocess_summary(summary_text, summary_type)
	return {"summary_text": summary_text, **processed}