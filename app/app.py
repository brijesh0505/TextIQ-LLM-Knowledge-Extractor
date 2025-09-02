from pathlib import Path
import json
from typing import List, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, JSONResponse

from .models import AnalyzeRequest, AnalyzeResponse, Metadata
from .services.nlp import guess_title, top_noun_keywords
from .services.llm import analyze_with_llm

from .db import SessionLocal, init_db
from .models_db import Analysis

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="TextIQ", version="0.2.1", lifespan=lifespan)

@app.on_event("startup")
def _startup():
    init_db()

@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    text = (req.text or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="`text` is required")
    try:
        llm_out = analyze_with_llm(text)
        meta = Metadata(
            title=guess_title(text),
            topics=llm_out["topics"],
            sentiment=llm_out["sentiment"],
            keywords=top_noun_keywords(text, k=3),
        )

        resp = AnalyzeResponse(summary=llm_out["summary"], metadata=meta)
        payload = resp.model_dump()

        
        with SessionLocal() as s:
            row = Analysis(
                text=text,
                summary=payload["summary"],
                title=payload["metadata"]["title"],
                topics_json=json.dumps(payload["metadata"]["topics"]),
                sentiment=payload["metadata"]["sentiment"],
                keywords_json=json.dumps(payload["metadata"]["keywords"]),
            )
            s.add(row)
            s.commit()

        return JSONResponse(payload)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

@app.get("/search")
def search(
    keyword: Optional[str] = Query(None, description="match keyword in stored keywords"),
    sentiment: Optional[str] = Query(None, pattern="^(positive|neutral|negative)$"),
    q: Optional[str] = Query(None, description="substring search in original text"),
    limit: int = Query(20, ge=1, le=100),
):
    """
    Examples:
      /search?keyword=ai
      /search?sentiment=neutral
      /search?q=customer
      /search?keyword=ai&sentiment=positive
    """
    try:
        keyword_lc = (keyword or "").strip().lower()
        q_lc = (q or "").strip().lower()

        with SessionLocal() as s:
            rows: List[Analysis] = (
                s.query(Analysis)
                 .order_by(Analysis.created_at.desc())
                 .limit(1000)
                 .all()
            )
        results = []
        for r in rows:
            if sentiment and r.sentiment != sentiment:
                continue
            if keyword_lc:
                try:
                    kws = [w.lower() for w in json.loads(r.keywords_json)]
                except Exception:
                    kws = []
                if keyword_lc not in kws:
                    continue
            if q_lc and q_lc not in (r.text or "").lower():
                continue

            results.append({
                "id": r.id,
                "summary": r.summary,
                "metadata": {
                    "title": r.title,
                    "topics": json.loads(r.topics_json),
                    "sentiment": r.sentiment,
                    "keywords": json.loads(r.keywords_json),
                },
                "created_at": r.created_at.isoformat() + "Z",
            })
            if len(results) >= limit:
                break

        return JSONResponse({"results": results})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

@app.get("/", response_class=HTMLResponse)
def index():
    html_path = Path(__file__).resolve().parents[1] / "static" / "index.html"
    if html_path.exists():
        return html_path.read_text(encoding="utf-8")
    return HTMLResponse("<h3>TextIQ</h3><p>POST text to /analyze</p>")
