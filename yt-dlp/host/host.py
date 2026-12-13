#!/usr/bin/env python3

import json
import os
import re
import struct
import subprocess
import sys

length = sys.stdin.buffer.read(4)
if len(length) != 4:
    sys.exit()

url = json.loads(sys.stdin.buffer.read(struct.unpack("<I", length)[0])).get("url", "")

sys.stdout.buffer.write(struct.pack("<I", 2) + b"{}")
sys.stdout.buffer.flush()

if not isinstance(url, str) or not re.match(r"https?://", url, re.IGNORECASE):
    sys.exit()

flags = 0
if sys.platform == "win32":
    flags = (
        subprocess.DETACHED_PROCESS
        | subprocess.CREATE_NEW_PROCESS_GROUP
        | subprocess.CREATE_BREAKAWAY_FROM_JOB
    )

subprocess.Popen(
    ["yt-dlp", "--no-playlist", "--paths", os.path.expanduser("~/Downloads"), "--", url],
    stdin=subprocess.DEVNULL,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    creationflags=flags,
    start_new_session=sys.platform != "win32",
)
