import os
import socket
import sys
import threading
import time
import webbrowser
import urllib.request
from dotenv import load_dotenv


def _existing_project_root():
    candidates = []
    executable_dir = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.getcwd()
    candidates.extend([
        executable_dir,
        os.path.dirname(executable_dir),
        os.path.dirname(os.path.dirname(executable_dir)),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")),
    ])
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        candidates.append(sys._MEIPASS)
    candidates.append(os.getcwd())

    for candidate in candidates:
        candidate = os.path.abspath(candidate)
        if os.path.isfile(os.path.join(candidate, ".env")) and os.path.isdir(os.path.join(candidate, "app")):
            return candidate
        if os.path.isdir(os.path.join(candidate, "app")) and os.path.isfile(os.path.join(candidate, "config.py")):
            return candidate
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


PROJECT_ROOT = _existing_project_root()
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Load configuration explicitly because frozen executables do not reliably
# inherit the source project's working directory or dotenv search path.
# A .env beside Dashboard.exe is preferred so deployment settings can be
# configured independently of the repository .env.
env_candidates = []
if getattr(sys, "frozen", False):
    executable_dir = os.path.dirname(sys.executable)
    env_candidates.extend([
        os.path.join(executable_dir, ".env"),
        os.path.join(os.path.dirname(executable_dir), ".env"),
    ])
env_candidates.append(os.path.join(PROJECT_ROOT, ".env"))
env_file = next((path for path in env_candidates if os.path.isfile(path)), None)
if env_file:
    load_dotenv(env_file, override=True)

os.chdir(PROJECT_ROOT)
from app import create_app


def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def main():
    port = find_free_port()
    url = "http://127.0.0.1:%d" % port
    app = create_app()

    server = threading.Thread(
        target=lambda: app.run(
            host="127.0.0.1",
            port=port,
            debug=False,
            threaded=True,
            use_reloader=False,
        ),
        daemon=True,
    )
    server.start()
    for _ in range(50):
        try:
            urllib.request.urlopen(url, timeout=0.2).close()
            break
        except Exception:
            time.sleep(0.1)

    try:
        import webview

        webview.create_window("Email Automation Dashboard", url, width=1280, height=820)
        webview.start()
    except ImportError:
        webbrowser.open(url)
        print("pywebview is not installed. Opened the dashboard in the default browser.")
        print("Press Enter to exit.")
        input()


if __name__ == "__main__":
    main()
