#!/usr/bin/env python3
import os
import re
import subprocess
import sys
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
import webbrowser

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(SCRIPT_DIR, "output.log")
URL_FILE = os.path.join(SCRIPT_DIR, "Url.txt")
VERSION_FILE = os.path.join(SCRIPT_DIR, "Version.txt")

REQUIRED_MODULES = {
    "requests": "requests",
    "bs4": "beautifulsoup4",
}

def log(msg):
    ts = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
    line = f"{ts} {msg}"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line)

def reset_log():
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"[LOG START] {datetime.now()}\n")
        f.write(f"[INFO] Script directory: " + SCRIPT_DIR + "\n")

def ensure_modules():
    for module, pip_name in REQUIRED_MODULES.items():
        try:
            __import__(module)
            log(f"[INFO] Module OK: {module}")
        except ImportError:
            log(f"[WARN] Missing module: {module} — installing {pip_name}")
            subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
            log(f"[INFO] Installed: {pip_name}")

def read_file(path):
    if not os.path.exists(path):
        log(f"[ERROR] Missing file: {path}")
        return ""
    return open(path, "r", encoding="utf-8").read().strip()

def write_file(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")

def get_version_from_steamrip(url: str) -> str:
    import requests
    from bs4 import BeautifulSoup

    log(f"[INFO] Fetching page: {url}")
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    try:
        r = requests.get(url, headers=headers, timeout=30)
        r.raise_for_status()
    except Exception as e:
        log(f"[ERROR] HTTP request failed: {e}")
        return ""

    soup = BeautifulSoup(r.text, "html.parser")

    for li in soup.find_all("li"):
        strong = li.find("strong")
        if strong and "version" in strong.text.lower():
            raw = li.get_text(strip=True)
            cleaned = re.sub(r"^Version\s*[:\-]?\s*", "", raw, flags=re.I)
            log(f"[INFO] Extracted version string: {cleaned}")
            return cleaned

    log("[ERROR] Version element not found.")
    return ""

def show_update_dialog(new_version: str) -> bool:
    root = tk.Tk()
    root.withdraw()
    msg = f"New version available:\n\n{new_version}\n\nUpdate now?"
    result = messagebox.askquestion("New Update Available", msg, icon="info")
    root.destroy()
    return result == "yes"

def main():
    reset_log()
    log("[INFO] Starting GameOS version updater")

    ensure_modules()

    url = read_file(URL_FILE)
    old_version = read_file(VERSION_FILE)

    if not url:
        log("[FATAL] Url.txt is empty or missing.")
        return 0

    log(f"[INFO] Stored version: {old_version}")

    new_version = get_version_from_steamrip(url)

    if not new_version:
        log("[ERROR] Failed to extract version.")
        return 0

    if new_version == old_version:
        log("[INFO] Version unchanged.")
        return 0

    log(f"[INFO] Version changed: {old_version} → {new_version}")

    if not show_update_dialog(new_version):
        log("[INFO] User chose Skip.")
        return 0

    log("[INFO] User chose Update.")
    write_file(VERSION_FILE, new_version)
    log("[INFO] Version.txt updated.")

    # NEW BEHAVIOUR: Open the SteamRip page in the default browser
    log(f"[INFO] Opening URL in default browser: {url}")
    webbrowser.open(url)

    log("[INFO] Update flow complete.")
    return 1

if __name__ == "__main__":
    try:
        exit(main())
    except Exception as e:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[FATAL] {e}\n")
        print(f"[FATAL] {e}")
        exit(0)
