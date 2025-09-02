import json
from fastapi.testclient import TestClient
from app.app import app

client = TestClient(app)

def test_analyze_and_search_flow():

    payload = {"text": "Sample Title\nThis product is great and customers love it."}
    r = client.post("/analyze", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert "summary" in data and "metadata" in data
    assert isinstance(data["metadata"]["keywords"], list)


    kw = data["metadata"]["keywords"][0]
    r2 = client.get(f"/search?keyword={kw}")
    assert r2.status_code == 200
    results = r2.json()["results"]
    assert isinstance(results, list)
    assert any(kw in [k.lower() for k in res["metadata"]["keywords"]] for res in results)
