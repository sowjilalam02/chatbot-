import os
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent / "chatbot-app"
BACKEND_DIR = PROJECT_ROOT / "backend"


def find_node_executable() -> tuple[str, str] | None:
    candidates = []
    if os.name == "nt":
        local_app_data = os.getenv("LOCALAPPDATA", "")
        candidates.extend(
            [
                Path(local_app_data) / "Programs" / "nodejs" / "node-v24.18.0-win-x64" / "node.exe",
                Path(local_app_data) / "Programs" / "nodejs" / "node.exe",
                Path("C:/Program Files/nodejs/node.exe"),
                Path("C:/Program Files (x86)/nodejs/node.exe"),
            ]
        )
        npm_candidates = [
            Path(local_app_data) / "Programs" / "nodejs" / "node-v24.18.0-win-x64" / "npm.cmd",
            Path(local_app_data) / "Programs" / "nodejs" / "npm.cmd",
            Path("C:/Program Files/nodejs/npm.cmd"),
            Path("C:/Program Files (x86)/nodejs/npm.cmd"),
        ]
    else:
        candidates = [Path("/usr/bin/node")]
        npm_candidates = [Path("/usr/bin/npm")]

    node_path = next((p for p in candidates if p.exists()), None)
    npm_path = next((p for p in npm_candidates if p.exists()), None)

    if node_path and npm_path:
        return str(node_path), str(npm_path)
    return None


def main() -> None:
    if not BACKEND_DIR.exists():
        raise SystemExit(
            "Could not find the chatbot project folder. Expected it at: "
            f"{PROJECT_ROOT}"
        )

    node_info = find_node_executable()
    if node_info is None:
        raise SystemExit(
            "Node.js/npm was not found. Install Node.js from https://nodejs.org/ and try again."
        )

    node_path, npm_path = node_info

    if not (BACKEND_DIR / "node_modules").exists():
        print("Installing backend dependencies...")
        subprocess.check_call([npm_path, "install"], cwd=BACKEND_DIR)

    print("Starting chatbot server...")
    subprocess.call([npm_path, "start"], cwd=BACKEND_DIR, env={**os.environ, "PATH": str(Path(node_path).parent) + os.pathsep + os.environ.get("PATH", "")})


if __name__ == "__main__":
    main()
