"""
Desktop App Launcher for MitoDock-PPI:
Starts the backend server if not already running on port 8765,
then opens MitoDock-PPI in a standalone Edge/Chrome App Window (or default browser).
"""
import os
import sys
import time
import shutil
import socket
import subprocess
import webbrowser

PORT = int(os.environ.get("MITODOCK_PORT", "8765"))
URL = f"http://127.0.0.1:{PORT}"
SERVER_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend", "server.py")


def is_port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", port)) == 0


def open_app_window(url: str):
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        shutil.which("msedge"),
        shutil.which("chrome"),
    ]
    for exe in candidates:
        if exe and os.path.exists(exe):
            subprocess.Popen([exe, f"--app={url}"])
            return
    webbrowser.open(url)


def main():
    if not is_port_open(PORT):
        subprocess.Popen([sys.executable, SERVER_SCRIPT])
        for _ in range(20):
            if is_port_open(PORT):
                break
            time.sleep(0.25)
    open_app_window(URL)


if __name__ == "__main__":
    main()
