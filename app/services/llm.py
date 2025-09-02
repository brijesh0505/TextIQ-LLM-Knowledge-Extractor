import os
from typing import Dict, List


_USE_OPENAI = bool(os.getenv("OPENAI_API_KEY"))

def _mock_llm(text: str) -> Dict[str, object]:
    snippet = text.strip().replace("\n", " ")
    if len(snippet) > 180:
        snippet = snippet[:177].rstrip() + "..."
    return {
        "summary": snippet if snippet else "No content provided.",
        "topics": ["general", "text", "analysis"],
        "sentiment": "neutral",
    }

def analyze_with_llm(text: str) -> Dict[str, object]:

    if not _USE_OPENAI:
        return _mock_llm(text)

    try:
        from openai import OpenAI
        client = OpenAI()

        system = (
            "You are a concise analyzer. "
            "Given a passage, return a 1–2 sentence summary, three short topics, "
            "and a single sentiment: positive, neutral, or negative. "
            "Respond as compact JSON with keys: summary, topics, sentiment."
        )
        user = text

        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.2,
        )
        content = resp.choices[0].message.content.strip()

        import json
        data = json.loads(content)

        summary = str(data.get("summary", "")).strip()
        topics: List[str] = list(data.get("topics", []))[:3]
        sentiment = str(data.get("sentiment", "neutral")).lower()
        if sentiment not in {"positive", "neutral", "negative"}:
            sentiment = "neutral"

        if not summary:
            summary = _mock_llm(text)["summary"]

        while len(topics) < 3:
            topics.append("topic")

        return {"summary": summary, "topics": topics, "sentiment": sentiment}

    except Exception:
        return _mock_llm(text)
