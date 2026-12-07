"""Rückfall, wenn der OneDrive-Sync nicht funktioniert hat.

Lädt die aktuell veröffentlichten OneDrive-PDFs von der Live-Seite (laut docs/files.json)
und legt sie wieder ins neue Pages-Paket. So bleibt der letzte Stand online, statt dass
die PDFs beim nächsten Deploy verschwinden.

Aufruf: fallback_live_docs.py <base_url> <docs_dir> <live_manifest_out> <onedrive_status>

Exit-Code 1 bricht den Build ab (die bisherige Seite bleibt dann unverändert online).
Das passiert, wenn der Live-Stand nicht vollständig geholt werden konnte.
"""
import json
import os
import sys
import urllib.parse
import urllib.request

base_url, docs_dir, manifest_out, status = sys.argv[1:5]
HEADERS = {"User-Agent": "tsv-navigator-pages-build", "Cache-Control": "no-cache"}


def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


try:
    raw = fetch(base_url + "/docs/files.json")
    manifest = json.loads(raw.decode("utf-8"))
except Exception as exc:  # noqa: BLE001
    if status == "unconfigured":
        print(f"::warning::Kein veröffentlichter Stand gefunden ({exc}). Es werden keine OneDrive-PDFs bereitgestellt.")
        sys.exit(0)
    print(f"::error::OneDrive-Sync fehlgeschlagen und der Live-Stand ist nicht abrufbar ({exc}). "
          "Deploy wird abgebrochen, die bisherige Seite bleibt online.")
    sys.exit(1)

with open(manifest_out, "wb") as f:
    f.write(raw)

os.makedirs(docs_dir, exist_ok=True)
restored, kept = [], []
for item in manifest.get("files", []):
    name = (item or {}).get("name") or ""
    if item.get("source") != "onedrive":
        continue
    if not name or name != os.path.basename(name) or name.startswith("."):
        print(f"::warning::Überspringe ungültigen Dateinamen aus dem Live-Stand: {name!r}")
        continue
    target = os.path.join(docs_dir, name)
    if os.path.exists(target):
        kept.append(name)  # von rclone (teilweise) frisch geholt
        continue
    try:
        data = fetch(base_url + "/docs/" + urllib.parse.quote(name))
    except Exception as exc:  # noqa: BLE001
        print(f"::error::Konnte {name} nicht von der Live-Seite laden ({exc}). "
              "Deploy wird abgebrochen, die bisherige Seite bleibt online.")
        sys.exit(1)
    tmp = target + ".part"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, target)
    restored.append(name)

print(f"Aus dem Live-Stand übernommen: {len(restored)} Datei(en); frisch von OneDrive: {len(kept)}.")
for name in restored:
    print(f"  ↺ {name}")
if status != "unconfigured":
    print("::warning::OneDrive war nicht erreichbar – die zuletzt veröffentlichten PDFs wurden übernommen. "
          "Verbindung erneuern: siehe README, Abschnitt „Wartung der Sync-Verbindung“.")
