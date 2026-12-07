"""Pflegt SYNC-PROTOKOLL.md: welche Dateien veröffentlicht sind und was sich geändert hat.

Aufruf: update_sync_log.py <files.json> <SYNC-PROTOKOLL.md> <heartbeat_tage> <commit_msg_out>

Die Protokolldatei wird nur neu geschrieben (und die Commit-Nachricht nur dann nach
<commit_msg_out> geschrieben), wenn sich Dateien oder der OneDrive-Status geändert haben
oder der letzte Protokoll-Commit mindestens <heartbeat_tage> Tage zurückliegt. Der
regelmäßige Commit verhindert, dass GitHub den Zeitplan nach 60 Tagen ohne Aktivität pausiert.
"""
import datetime
import json
import os
import re
import sys

try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("Europe/Berlin")
except Exception:  # noqa: BLE001
    TZ = datetime.timezone.utc

MAX_HISTORY = 300
STATE_RE = re.compile(r"<!-- sync-state: (.*?) -->")
HISTORY_HEADING = "## Verlauf"

manifest_path, log_path, heartbeat_days, msg_out = sys.argv[1:5]
heartbeat = datetime.timedelta(days=float(heartbeat_days))

with open(manifest_path, encoding="utf-8") as f:
    manifest = json.load(f)

now = datetime.datetime.now(datetime.timezone.utc)
status = (manifest.get("onedrive") or {}).get("status") or "ok"
last_success = (manifest.get("onedrive") or {}).get("lastSuccessAt")
files = manifest.get("files", [])
new_files = {item["name"]: item.get("sha256") or str(item.get("size")) for item in files}

old_text = ""
if os.path.isfile(log_path):
    with open(log_path, encoding="utf-8") as f:
        old_text = f.read()

old_state = {}
m = STATE_RE.search(old_text)
if m:
    try:
        old_state = json.loads(m.group(1))
    except ValueError:
        old_state = {}

old_history = []
if HISTORY_HEADING in old_text:
    tail = old_text.split(HISTORY_HEADING, 1)[1]
    old_history = [line for line in tail.splitlines() if line.startswith("- ")]


def local(ts):
    return ts.astimezone(TZ).strftime("%d.%m.%Y %H:%M")


def parse_ts(value):
    try:
        return datetime.datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None


old_files = old_state.get("files")
old_status = old_state.get("onedriveStatus")
last_commit = parse_ts(old_state.get("lastCommitAt"))

entries = []
if old_files is None:
    entries.append(f"Protokoll begonnen – {len(new_files)} Datei(en) veröffentlicht")
else:
    added = sorted(n for n in new_files if n not in old_files)
    removed = sorted(n for n in old_files if n not in new_files)
    changed = sorted(n for n in new_files if n in old_files and new_files[n] != old_files[n])
    parts = []
    if added:
        parts.append("neu: " + ", ".join(added))
    if changed:
        parts.append("geändert: " + ", ".join(changed))
    if removed:
        parts.append("entfernt: " + ", ".join(removed))
    if parts:
        entries.append("; ".join(parts))

if old_status is not None and old_status != status:
    if status == "ok":
        entries.append("OneDrive-Verbindung funktioniert wieder")
    elif status == "failed":
        entries.append("⚠️ OneDrive-Verbindung fehlgeschlagen – zuletzt veröffentlichte PDFs übernommen")
    else:
        entries.append("⚠️ OneDrive-Sync nicht eingerichtet (Secret RCLONE_CONFIG fehlt)")

reason = "changes"
if not entries:
    if last_commit is not None and now - last_commit < heartbeat:
        print("Keine Änderungen, kein Protokoll-Commit nötig.")
        sys.exit(0)
    entries.append("Keine Änderungen (regelmäßiges Lebenszeichen, damit der Zeitplan aktiv bleibt)")
    reason = "heartbeat"

stamp = local(now)
history = [f"- {stamp} – {e}" for e in entries] + old_history
history = history[:MAX_HISTORY]

state = {
    "files": new_files,
    "onedriveStatus": status,
    "lastCommitAt": now.isoformat(),
}

status_text = {
    "ok": "funktioniert",
    "failed": "⚠️ fehlgeschlagen – es wird der zuletzt veröffentlichte Stand ausgeliefert",
    "unconfigured": "⚠️ nicht eingerichtet",
}.get(status, status)
success_ts = parse_ts(last_success)
if status != "ok" and success_ts:
    status_text += f" (letzter erfolgreicher Sync: {local(success_ts)})"


def fmt_size(n):
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n / (1024 * 1024):.1f} MB"


lines = [
    f"<!-- sync-state: {json.dumps(state, ensure_ascii=False, separators=(',', ':'))} -->",
    "# Sync-Protokoll",
    "",
    "Diese Datei wird automatisch von der GitHub Action *Sync OneDrive & Deploy Pages* gepflegt. "
    "Bitte nicht von Hand bearbeiten.",
    "",
    f"**Stand:** {stamp} · **OneDrive-Verbindung:** {status_text}",
    "",
    f"## Veröffentlichte Dateien ({len(files)})",
    "",
    "| Datei | Größe | Quelle |",
    "| :--- | ---: | :--- |",
]
for item in files:
    src = "Admin-Upload" if item.get("source") == "upload" else "OneDrive"
    lines.append(f"| `{item['name']}` | {fmt_size(int(item.get('size') or 0))} | {src} |")
lines += ["", HISTORY_HEADING, ""] + history + [""]

with open(log_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

if reason == "heartbeat":
    message = "Sync-Protokoll: Lebenszeichen, keine Änderungen"
else:
    message = "Sync-Protokoll: " + entries[0]
    if len(message) > 100:
        message = message[:97] + "…"
body = "\n".join(f"- {e}" for e in entries)
with open(msg_out, "w", encoding="utf-8") as f:
    f.write(message + "\n\n" + body + "\n")
print(message)
