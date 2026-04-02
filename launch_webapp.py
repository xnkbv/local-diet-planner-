from __future__ import annotations

import subprocess
import sys
import time
import urllib.request
import webbrowser


URL = "http://127.0.0.1:8501"


def wait_for_server(url: str, timeout: int = 30) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2):
                return True
        except Exception:
            time.sleep(1)
    return False


def main() -> int:
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "app.py",
            "--server.address",
            "127.0.0.1",
            "--server.headless",
            "true",
            "--browser.gatherUsageStats",
            "false",
        ]
    )

    if wait_for_server(URL):
        webbrowser.open_new(URL)
        print(f"Web app is running at {URL}")
    else:
        print("Streamlit did not start in time.")
        server.terminate()
        return 1

    try:
        return server.wait()
    except KeyboardInterrupt:
        server.terminate()
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
