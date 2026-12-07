"""Schreibt das Secret RCLONE_CONFIG (Klartext oder Base64) als rclone.conf-Datei."""
import base64
import os
import sys

out_path = sys.argv[1]
raw = os.environ["RCLONE_CONFIG"].strip()
if "[" in raw:
    data = raw.encode("utf-8")
    if not data.endswith(b"\n"):
        data += b"\n"
else:
    data = base64.b64decode(raw, validate=True)

with open(out_path, "wb") as f:
    f.write(data)
os.chmod(out_path, 0o600)
