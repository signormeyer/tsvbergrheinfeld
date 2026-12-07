"""Kopiert uploads/ nach docs/, schreibt docs/files.json und die Zusammenfassung des Laufs.

Umgebungsvariablen:
  DOCS_DIR          Zielordner im Pages-Paket (Standard: _site/docs)
  UPLOADS_DIR       Admin-Uploads im Repo (Standard: uploads)
  BASE_URL          Öffentliche Adresse der Seite
  ONEDRIVE_STATUS   ok | failed | unconfigured
  LIVE_MANIFEST     Pfad zur files.json der Live-Seite (nur bei Rückfall vorhanden)
"""
import datetime
import hashlib
import json
import os
import shutil
import urllib.parse

docs_dir = os.environ.get("DOCS_DIR") or "_site/docs"
uploads_dir = os.environ.get("UPLOADS_DIR") or "uploads"
base_url = os.environ.get("BASE_URL") or "https://signormeyer.github.io/tsvbergrheinfeld"
status = os.environ.get("ONEDRIVE_STATUS") or "ok"
live_manifest_path = os.environ.get("LIVE_MANIFEST") or ""

now = datetime.datetime.now(datetime.timezone.utc).isoformat()
os.makedirs(docs_dir, exist_ok=True)

sources = {}
for name in os.listdir(docs_dir):
    if name == "files.json":
        continue
    if os.path.isfile(os.path.join(docs_dir, name)):
        sources[name] = "onedrive"

if os.path.isdir(uploads_dir):
    for name in os.listdir(uploads_dir):
        src = os.path.join(uploads_dir, name)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(docs_dir, name))
            sources[name] = "upload"


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


files = []
for name in sorted(sources.keys(), key=lambda s: s.lower()):
    full = os.path.join(docs_dir, name)
    if os.path.isfile(full):
        files.append({
            "name": name,
            "path": f"docs/{name}",
            "size": os.path.getsize(full),
            "source": sources[name],
            "sha256": sha256_of(full),
        })

last_success = now if status == "ok" else None
if status != "ok" and live_manifest_path and os.path.isfile(live_manifest_path):
    try:
        with open(live_manifest_path, encoding="utf-8") as f:
            live = json.load(f)
        last_success = (live.get("onedrive") or {}).get("lastSuccessAt") or live.get("generatedAt")
    except Exception:  # noqa: BLE001
        pass

manifest = {
    "generatedAt": now,
    "onedrive": {"status": status, "lastSuccessAt": last_success},
    "files": files,
}
with open(os.path.join(docs_dir, "files.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
    f.write("\n")


def fmt_size(n):
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n / (1024 * 1024):.1f} MB"


summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
if summary_path:
    status_line = {
        "ok": "✅ OneDrive-Sync erfolgreich.",
        "failed": "⚠️ **OneDrive-Sync fehlgeschlagen** – die zuletzt veröffentlichten PDFs wurden übernommen. "
                  "Verbindung erneuern: siehe README, Abschnitt „Wartung der Sync-Verbindung“.",
        "unconfigured": "⚠️ Secret `RCLONE_CONFIG` ist nicht gesetzt – OneDrive-Sync übersprungen.",
    }.get(status, status)
    lines = [
        "## Synchronisierte Dokumente (`docs/`)",
        "",
        status_line,
        "",
        f"Insgesamt **{len(files)}** Datei(en):",
        "",
        "| Dateiname | Größe | Quelle | Direktlink |",
        "| :--- | ---: | :--- | :--- |",
    ]
    for item in files:
        name = item["name"]
        src_label = "Admin-Upload" if item["source"] == "upload" else "OneDrive-Sync"
        if name.lower().endswith(".pdf"):
            title = name[:-4]
            link = f"{base_url}/viewer.html?file={urllib.parse.quote(item['path'])}&title={urllib.parse.quote(title)}"
        else:
            link = f"{base_url}/docs/{urllib.parse.quote(name)}"
        lines.append(f"| `{name}` | {fmt_size(item['size'])} | {src_label} | [Öffnen]({link}) |")
    with open(summary_path, "a", encoding="utf-8") as sf:
        sf.write("\n".join(lines) + "\n")
