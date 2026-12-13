
import subprocess
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent
API_URL = "http://127.0.0.1:8000/docs"


def api_is_running():
    try:
        with urllib.request.urlopen(API_URL, timeout=3) as response:
            return response.status == 200
    except Exception:
        return False


def run_step(title, command, cwd):
    print(f"\n{'=' * 55}", flush=True)
    print(title, flush=True)
    print("=" * 55, flush=True)

    result = subprocess.run(
        [sys.executable, *command],
        cwd=ROOT / cwd
    )

    if result.returncode != 0:
        print(f"\nFAILED: {title}", flush=True)
        sys.exit(result.returncode)

    print(f"\nSUCCESS: {title}", flush=True)


def main():
    print("\nAI TECH CONSULTANT - PROJECT LAUNCHER", flush=True)

    api_process = None

    if api_is_running():
        print("Using existing Knowledge Brain API.", flush=True)
    else:
        print("Starting Knowledge Brain API...", flush=True)

        api_dir = ROOT / "task1-knowledge-brain" / "api"

        api_process = subprocess.Popen(
            [
                sys.executable, "-m", "uvicorn",
                "main:app",
                "--host", "127.0.0.1",
                "--port", "8000"
            ],
            cwd=api_dir
        )

        for _ in range(15):
            if api_is_running():
                break
            if api_process.poll() is not None:
                print("Knowledge Brain API failed to start.")
                sys.exit(1)
            time.sleep(1)
        else:
            print("Knowledge Brain API did not become ready.")
            api_process.terminate()
            sys.exit(1)

    try:
        run_step(
            "TASK 2 - EMAIL CLASSIFICATION",
            ["classifier_agent.py"],
            "task2-inbox-agent"
        )

        run_step(
            "TASK 2 - REPLY DRAFTING",
            ["reply_drafter.py"],
            "task2-inbox-agent"
        )

        run_step(
            "TASK 3 - MEETING TO SCOPE",
            ["run_workflow.py"],
            "task3-meeting-to-scope"
        )

        print("\nALL AUTOMATED WORKFLOWS COMPLETED.", flush=True)
        print("API documentation: " + API_URL, flush=True)

        if api_process is None:
            print("Existing API left running.", flush=True)
        else:
            print("New API remains running. Press Ctrl+C to stop.", flush=True)
            api_process.wait()

    except KeyboardInterrupt:
        print("\nStopping launcher...", flush=True)

    finally:
        if api_process is not None and api_process.poll() is None:
            api_process.terminate()
            api_process.wait()


if __name__ == "__main__":
    main()
