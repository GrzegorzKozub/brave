#!/usr/bin/env python3

import json
import os
import re
import struct
import subprocess
import sys

DOWNLOADS = os.path.realpath(os.path.expanduser("~/Downloads"))
WINDOWS = sys.platform == "win32"


def receive() -> dict[str, str]:
    length = sys.stdin.buffer.read(4)
    if len(length) != 4:
        sys.exit()
    return json.loads(sys.stdin.buffer.read(struct.unpack("<I", length)[0]))


def send(message: dict[str, str | None]) -> None:
    data = json.dumps(message).encode()
    sys.stdout.buffer.write(struct.pack("<I", len(data)) + data)
    sys.stdout.buffer.flush()


def play(path: str) -> None:
    send({})
    path = os.path.realpath(path)
    if not os.path.isfile(path) or not path.startswith(DOWNLOADS + os.sep):
        return
    flags = 0
    if WINDOWS:
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP

    def start(extra: int = 0) -> None:
        subprocess.Popen(
            ["mpv", "--", path],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=flags | extra,
            start_new_session=not WINDOWS,
        )

    if not WINDOWS:
        start()
        return
    try:
        start(subprocess.CREATE_BREAKAWAY_FROM_JOB)
    except PermissionError:
        start()


def download(url: str) -> None:
    if not re.match(r"https?://", url, re.IGNORECASE):
        send({"error": "Not a web page"})
        return

    yt_dlp = subprocess.Popen(
        [
            "yt-dlp",
            "--no-playlist",
            "--no-simulate",
            "--quiet",
            "--no-warnings",
            "--encoding",
            "utf-8",
            "--print",
            "before_dl:title %(title)s",
            "--print",
            "after_move:file %(filepath)s",
            "--paths",
            DOWNLOADS,
            "--",
            url,
        ],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"},
        creationflags=subprocess.CREATE_NO_WINDOW if WINDOWS else 0,
    )

    file = error = None
    for line in yt_dlp.stdout or []:
        kind, _, value = line.strip().partition(" ")
        if kind == "title":
            send({"title": value})
        elif kind == "file":
            file = value
        elif kind == "ERROR:":
            error = value

    if yt_dlp.wait() == 0:
        send({"done": file})
    else:
        send({"error": error or "Download failed"})


message = receive()
if "play" in message:
    play(message["play"])
elif "url" in message:
    download(message["url"])
