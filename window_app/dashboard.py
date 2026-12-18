import os
import socket
import sys
import threading
import time
import webbrowser
import urllib.request


PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Keep the existing Flask application and configuration unchanged.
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
