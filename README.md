# TextIQ – LLM Knowledge Extractor

A lightweight prototype that takes unstructured text and extracts a **summary + structured metadata** (title, topics, sentiment, keywords).  
Built with **FastAPI**, **SQLite**, **NLTK**, and optional **OpenAI API** integration.

---

## 🚀 Features
- **Analyze endpoint** (`POST /analyze`):
  - 1–2 sentence **summary**
  - Metadata in JSON:
    - `title`
    - `topics` (3)
    - `sentiment` (positive/neutral/negative)
    - `keywords` (top 3 nouns from text)
- **Search endpoint** (`GET /search`):
  - Filter past analyses by `keyword`, `sentiment`, or text query `q`.
- **Web UI** (http://127.0.0.1:8000/):
  - Paste text → get results instantly.
- **Mock mode** (no API key required).
- **Real LLM mode** (set `OPENAI_API_KEY` to use OpenAI GPT-4o-mini).
- **SQLite persistence**.
- **Basic tests** (`pytest`).
- **Dockerfile** for containerized runs.

---

## 📦 Installation

Clone the repo and install dependencies:

```bash
cd TextIQ
pip install -r requirements.txt


Download NLTK data (first time only):
# import nltk
# nltk.download('punkt')
# nltk.download('averaged_perceptron_tagger')
# nltk.download('stopwords')


▶️ Running the App
uvicorn app.app:app --reload --port 8000


Docker
# docker build -t textiq .
# docker run -p 8000:8000 textiq


🔑 OpenAI vs Mock Mode


Mock mode (default):
No API key needed.
Topics always ["general","text","analysis"]
Sentiment always "neutral"

Real OpenAI mode:
Export your API key before starting the server:

Windows PowerShell
setx OPENAI_API_KEY "sk-yourkey"
uvicorn app.app:app --reload --port 8000



⚙️ Design Choices
FastAPI → quick to build, clean API schema, async-ready.
SQLite → lightweight persistence, easy to ship in repo.
NLTK → simple keyword extraction (deterministic).
Mock LLM → ensures app works without credentials.
Optional OpenAI API → demonstrates real LLM integration when available.

⚖️ Trade-offs
Mock summaries are truncated text → not as smart as an LLM.
Keywords use a simple noun-frequency heuristic (not semantic).
SQLite chosen over Postgres for simplicity; not production-scalable.
Sentiment/topics limited in mock mode; real results need an API key.


Test /search via:
http://127.0.0.1:8000/search?keyword=ai
http://127.0.0.1:8000/search?sentiment=neutral
http://127.0.0.1:8000/search?q=customer


