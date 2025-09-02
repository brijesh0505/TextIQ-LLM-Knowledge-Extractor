# Python base
FROM python:3.11-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl && \
    rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY static ./static
RUN python - <<'PY'
import nltk
for p in ['punkt','averaged_perceptron_tagger','stopwords']:
    try:
        nltk.download(p, quiet=True)
    except Exception:
        pass
PY
EXPOSE 8000
CMD ["uvicorn", "app.app:app", "--host", "0.0.0.0", "--port", "8000"]
