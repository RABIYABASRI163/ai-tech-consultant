
import json
import time
import urllib.request
import urllib.error
from pathlib import Path


MAX_RETRIES = 4
RETRY_DELAYS = [5, 10, 20]


def get_api_key():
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

    retryable_errors = {429, 500, 502, 503, 504}

    for attempt in range(MAX_RETRIES):

        try:
            with urllib.request.urlopen(
                request,
                timeout=180
            ) as response:

                data = json.loads(response.read())

            return data["candidates"][0]["content"]["parts"][0]["text"]

        except urllib.error.HTTPError as error:

            error_details = error.read().decode("utf-8")

            if error.code not in retryable_errors:
                raise RuntimeError(
                    f"Gemini API error: {error.code} - {error_details}"
                )

            if attempt == MAX_RETRIES - 1:
                raise RuntimeError(
                    f"Gemini failed after {MAX_RETRIES} attempts: "
                    f"{error.code} - {error_details}"
                )

            delay = RETRY_DELAYS[attempt]

            print(
                f"Gemini temporarily unavailable "
                f"({error.code}). Retrying in {delay} seconds..."
            )

            time.sleep(delay)

        except urllib.error.URLError as error:

            if attempt == MAX_RETRIES - 1:
                raise RuntimeError(
                    f"Gemini connection failed: {error}"
                )

            delay = RETRY_DELAYS[attempt]

            print(
                f"Connection problem. Retrying in {delay} seconds..."
            )

            time.sleep(delay)


if __name__ == "__main__":

    prompt = (
        "Explain what a Knowledge Checker agent does "
        "in two simple sentences."
    )

    result = generate_text(prompt)

    print("\nGEMINI RESPONSE\n")
    print(result)
