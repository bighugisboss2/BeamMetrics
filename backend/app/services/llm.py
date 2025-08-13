import os
from typing import List, Dict, Any

from tenacity import retry, stop_after_attempt, wait_exponential


class LLMClient:
    def __init__(self) -> None:
        self.provider = os.getenv("LLM_PROVIDER", "groq").lower()
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.hf_api_token = os.getenv("HUGGINGFACEHUB_API_TOKEN")
        self.groq_model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

    def _has_llm(self) -> bool:
        if self.provider == "groq":
            return bool(self.groq_api_key)
        if self.provider in ("hf", "huggingface"):
            return bool(self.hf_api_token)
        return False

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8))
    def summarize(self, chunks: List[str], summary_type: str, extra_prompt: str | None = None) -> str:
        if not self._has_llm():
            joined = "\n".join(chunks)[:4000]
            return f"[Fallback {summary_type} summary]\n" + joined[:1500]

        if self.provider == "groq":
            try:
                return self._summarize_groq(chunks, summary_type, extra_prompt)
            except Exception:
                joined = "\n".join(chunks)[:4000]
                return f"[Fallback {summary_type} summary due to LLM error]\n" + joined[:1500]
        else:
            return self._summarize_hf(chunks, summary_type, extra_prompt)

    def classify(self, text: str, labels: List[str]) -> str:
        if not self._has_llm():
            lower = text.lower()
            for label in labels:
                key = label.lower()
                if key in lower:
                    return label
            return labels[0] if labels else "uncategorized"

        if self.provider == "groq":
            try:
                return self._classify_groq(text, labels)
            except Exception:
                # heuristic fallback
                lower = text.lower()
                for label in labels:
                    if label.lower() in lower:
                        return label
                return labels[0] if labels else "uncategorized"
        else:
            return self._classify_hf(text, labels)

    # --- Provider-specific implementations ---
    def _build_prompt(self, chunks: List[str], summary_type: str, extra_prompt: str | None) -> str:
        type_instructions = {
            "materials": "Extract and summarize all materials and products specified. Return concise bullet points.",
            "materials_with_suppliers": "Extract materials/products and recommend potential suppliers. Be specific and structured.",
            "methods": "Summarize construction methods and execution procedures with steps and QA notes.",
            "full": "Provide a full executive summary covering materials, methods, and key requirements.",
        }
        base = type_instructions.get(summary_type, type_instructions["full"]) 
        user_extra = f"\nAdditional Instructions: {extra_prompt}" if extra_prompt else ""
        return f"You are a construction specification analyst. {base}{user_extra}\n\n--- DOCUMENT CHUNKS ---\n" + "\n\n".join(chunks)

    def _groq_create(self, client, payload: Dict[str, Any]):
        # Try multiple parameter names for max tokens to avoid API/version mismatch
        for key in ("max_completion_tokens", "max_output_tokens", "max_tokens"):
            p = payload.copy()
            p[key] = p.pop("_max_tokens")
            try:
                return client.chat.completions.create(**p)
            except Exception:
                continue
        # If all fail, raise the last error by calling with no max tokens
        p = payload.copy()
        p.pop("_max_tokens", None)
        return client.chat.completions.create(**p)

    def _summarize_groq(self, chunks: List[str], summary_type: str, extra_prompt: str | None) -> str:
        from groq import Groq

        prompt = self._build_prompt(chunks, summary_type, extra_prompt)
        client = Groq(api_key=self.groq_api_key)
        payload = {
            "model": self.groq_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3,
            "top_p": 1,
            "stream": False,
            "_max_tokens": 512,
        }
        completion = self._groq_create(client, payload)
        text = (completion.choices[0].message.content or "").strip()
        if len(text) > 4000:
            text = text[:4000] + "\n\n[truncated]"
        return text

    def _summarize_hf(self, chunks: List[str], summary_type: str, extra_prompt: str | None) -> str:
        return self._build_prompt(chunks, summary_type, extra_prompt)[:2000]

    def _classify_groq(self, text: str, labels: List[str]) -> str:
        from groq import Groq

        label_str = ", ".join(labels)
        prompt = (
            "Classify the following document into one of the labels: "
            f"{label_str}. Respond with only the label.\n\n{text[:6000]}"
        )
        client = Groq(api_key=self.groq_api_key)
        payload = {
            "model": self.groq_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,
            "top_p": 1,
            "stream": False,
            "_max_tokens": 32,
        }
        completion = self._groq_create(client, payload)
        text = (completion.choices[0].message.content or "").strip()
        if len(text) > 512:
            text = text[:512]
        return text

    def _classify_hf(self, text: str, labels: List[str]) -> str:
        lower = text.lower()
        best = labels[0]
        best_score = -1
        for label in labels:
            score = lower.count(label.lower())
            if score > best_score:
                best_score = score
                best = label
        return best 