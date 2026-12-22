import os
import requests

URL = "https://generativelanguage.googleapis.com/v1beta/models"

def _post(path, body):
    r = requests.post(f"{URL}/{path}", json=body, timeout=120,
                      headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    r.raise_for_status()
    return r.json()

def embed(texts):
    reqs = [{"model": "models/gemini-embedding-2",
             "content": {"parts": [{"text": t}]}} for t in texts]
    data = _post("gemini-embedding-2:batchEmbedContents", {"requests": reqs})
    return [e["values"] for e in data["embeddings"]]

def generate(prompt):
    data = _post("gemini-3.5-flash-lite:generateContent",
                 {"contents": [{"parts": [{"text": prompt}]}]})
    parts = data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts)