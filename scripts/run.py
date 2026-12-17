"""One local process group. Ctrl+C shuts down both services."""

import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]


def main():
    env = os.environ.copy()
    ready = all((ROOT / ".runtime" / "models" / name / "model_int8.onnx").is_file()
                for name in ("e5", "smol"))
    env.setdefault("NOVA_MODELS", "1" if ready else "0")
    commands = [
        ["uvicorn", "backend.main:create_app", "--factory", "--host", "127.0.0.1",
         "--port", "8000", "--no-access-log"],
        ["streamlit", "run", "frontend/app.py", "--server.address=127.0.0.1",
         "--server.headless=true", "--browser.gatherUsageStats=false", "--server.port=8501"]
    ]
    children = []
    try:
        for command in commands:
            child = subprocess.Popen([sys.executable, "-m", *command], cwd=ROOT, env=env)
            children.append(child)
            if len(children) == 1:
                for _ in range(120):
                    if child.poll() is not None:
                        raise RuntimeError("API startup failed")
                    try:
                        if httpx.get("http://127.0.0.1:8000/health", trust_env=False).is_success:
                            break
                    except httpx.HTTPError:
                        pass
                    time.sleep(.25)
                else:
                    raise RuntimeError("API startup timed out")
        while all(child.poll() is None for child in children):
            time.sleep(.5)
    except KeyboardInterrupt:
        pass
    finally:
        for child in children:
            if child.poll() is None:
                child.terminate()
            child.wait()


if __name__ == "__main__":
    main()
