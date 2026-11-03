"""Probe which Gemini models accept generateContent with the repo's AI Studio key (key never printed)."""
import sys
import requests
from dotenv import dotenv_values

k = dotenv_values("backend/.env").get("OPENAI_API_KEY")
for m in sys.argv[1:]:
    try:
        r = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
            headers={"x-goog-api-key": k},
            json={"contents": [{"parts": [{"text": "Say OK"}]}]},
            timeout=40,
        )
        print(m, r.status_code, r.text[:140].replace(k, "***").replace("\n", " "), flush=True)
    except Exception as e:  # noqa: BLE001
        print(m, "ERR", type(e).__name__, flush=True)
