import json, urllib.request
from pathlib import Path
env_path = next(p for p in [Path(__file__).resolve().parents[i] / ".env" for i in range(5)] if p.exists())
env = env_path.read_text(encoding="utf-8")
key = next(l.split("=", 1)[1].strip() for l in env.splitlines() if l.startswith("GEMINI_API_KEY="))

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-4-argon:generateContent?key={key}"
body = json.dumps({"contents": [{"parts": [{"text": "Say hello in five words."}]}]}).encode("utf-8")
req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=60) as r:
    print(json.loads(r.read())["candidates"][0]["content"]["parts"][0]["text"])