
import json
import urllib.request
import urllib.error
from pathlib import Path


def get_api_key():
    # Locate the existing Task 1 .env file
    env_path = (
        Path(__file__).resolve().parents[1]
        / "task1-knowledge-brain"
        / ".env"
    )

    if not env_path.exists():
        raise FileNotFoundError(
            f".env file not found at: {env_path}"
        )

    env = env_path.read_text(encoding="utf-8")

    for line in env.splitlines():
        if line.startswith("GEMINI_API_KEY="):
            key = line.split("=", 1)[1].strip().strip('"').strip("'")

            if key:
                return key

    raise RuntimeError("GEMINI_API_KEY not found in .env")


def generate_text(prompt):
    key = get_api_key()

    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/gemini-3.8-flash:generateContent?key={key}"
    )

    body = json.dumps({
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            data = json.loads(response.read())

        return data["candidates"][0]["content"]["parts"][0]["text"]

    except urllib.error.HTTPError as error:
        error_details = error.read().decode("utf-8")

        raise RuntimeError(
            f"Gemini API error: {error.code} - {error_details}"
        )


if __name__ == "__main__":
    prompt = (
        "Explain what a Knowledge Checker agent does "
        "in two simple sentences."
    )

    result = generate_text(prompt)

    print("\nGEMINI RESPONSE\n")
    print(result)
