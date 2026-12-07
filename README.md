# TSV Bergrheinfeld – Handball Navigator

Der zentrale Einstiegspunkt für alle wichtigen Informationen, Dokumente und Links rund um den Handballbetrieb des TSV 1907 Bergrheinfeld.

## Wichtigste Links

- **Website (Handball Navigator):** https://signormeyer.github.io/tsvbergrheinfeld/
- **Admin-Bereich:** https://signormeyer.github.io/tsvbergrheinfeld/admin.html
- **Sync-Status & aktuelle Dateiliste (GitHub Actions):** https://github.com/signormeyer/tsvbergrheinfeld/actions

---

## Aufbau des Projekts

| Datei / Ordner | Zweck |
| :--- | :--- |
| `index.html` | Dynamische Oberfläche für Startseite und alle Unterbereiche (`?page=...`) |
| `data/navigator.json` | Zentrale Konfiguration aller Bereiche, Kacheln und Rollen-Passwort-Hashes |
| `seite.html` | Zeigt aus OneDrive gesyncte HTML-Dateien abgeschottet an (Kachel-Aktion „HTML-Seite öffnen“) |
| `galerie.html` | Bildergalerie aus OneDrive-Embed-Links (Kachel-Aktion „Bildergalerie“) |
| `viewer.html` + `vendor/pdfjs/` | Selbst gehosteter PDF-Viewer (Mozilla PDF.js, kein externes CDN) mit Zoom und direktem Download |
| `admin.html` | Browser-Admin-Oberfläche zum Bearbeiten von Kacheln, Bereichen, Rollen und Datei-Uploads |
| `assets/auth.js` & `assets/logo.png` | Client-seitige Rollen-Passwortprüfung (gesalzener SHA-256) und Vereinslogo |
| `uploads/` | Über `admin.html` hochgeladene Dateien (werden beim Build nach `docs/` kopiert) |
| `.github/workflows/sync-onedrive-pages.yml` | Automatischer Sync aus OneDrive + `uploads/` nach GitHub Pages (`docs/`) |
| `.github/scripts/` | Hilfsskripte des Workflows (Rückfall auf den Live-Stand, `files.json`, Sync-Protokoll) |
| `SYNC-PROTOKOLL.md` | Wird automatisch vom Workflow gepflegt: veröffentlichte Dateien und Verlauf der Änderungen |
| `HandballNavigator-*.html` | Weiterleitungen für frühere Lesezeichen (`Vereinsbereich`, `Elternbereich`, `Formulare`) |

---

## Wartung im Alltag

### 1. PDFs über OneDrive aktualisieren
- Alle PDFs im OneDrive-Ordner **`Dokumente/NavigatorDokumenteSync`** werden automatisch alle **30 Minuten** (sowie bei jedem Push und per manuellem Klick auf *Run workflow*) in den öffentlichen Ordner `docs/` auf GitHub Pages gespiegelt.
- **Datei ersetzen:** Neue Version einfach mit **exakt demselben Dateinamen** im OneDrive-Ordner ablegen/überschreiben – alle Links bleiben stabil.
- **Maximale Dateigröße:** `100 MB` pro Datei. Synchronisiert werden `.pdf`- und `.html`-Dateien, andere Formate werden ignoriert.
- **Eigene HTML-Seiten:** `.html`-Dateien im OneDrive-Ordner landen ebenfalls unter `docs/` und lassen sich im Admin-Bereich über die Kachel-Aktion **„HTML-Seite öffnen“** auswählen. Sie werden in einem abgeschotteten Rahmen angezeigt: JavaScript läuft, hat aber keinen Zugriff auf die Daten der Website (z. B. das GitHub-Token im Admin-Bereich). Am besten CSS und JavaScript direkt in die Datei schreiben; Links, die die ganze Seite verlassen sollen, brauchen `target="_top"` oder `target="_blank"`.
- **Keine PDF-eigene Verschlüsselung setzen**, wenn das Dokument direkt im Viewer aufgehen soll (für den Zugangsschutz besser eine Rolle im Admin-Bereich verwenden).

### 2. Kacheln, Unterbereiche, Rollen & Uploads pflegen (`admin.html`)
1. Einen **Fine-grained GitHub Token** unter https://github.com/settings/personal-access-tokens/new anlegen:
   - *Repository access:* **Only select repositories** → `tsvbergrheinfeld`
   - *Repository permissions:* **Contents → Read and write**
   - Für den Knopf **„Sync jetzt starten“** zusätzlich: **Actions → Read and write** (lässt sich bei einem bestehenden Token nachträglich ergänzen)
2. https://signormeyer.github.io/tsvbergrheinfeld/admin.html öffnen und mit dem Token anmelden (das Token bleibt ausschließlich lokal im Browser).
3. Im Admin-Bereich lassen sich:
   - neue **Kacheln** anlegen, bearbeiten, umsortieren (`↑`/`↓`) oder löschen,
   - neue **Unterbereiche** erstellen (wie `Vereinsbereich` oder `Elternbereich`),
   - **Dateien bis 25 MB** direkt im Browser hochladen (werden im Repo unter `uploads/` gespeichert und beim Deployment zusammen mit den OneDrive-PDFs unter `docs/` ausgeliefert),
   - **Rollen mit Passwort** anlegen und einzelnen Kacheln oder ganzen Bereichen zuweisen,
   - im Tab **Dokumente** den OneDrive-Sync mit **„Sync jetzt starten“** sofort auslösen und den Zustand der OneDrive-Verbindung sehen.
4. Auf **„Änderungen auf GitHub speichern“** klicken – nach ca. 30–60 Sekunden ist die aktualisierte Seite live.

> **Sicherheitshinweis zu Rollen-Passwörtern:** Da GitHub Pages eine statische Website ist, dienen die Rollen-Passwörter (gesalzener SHA-256-Hash) als komfortabler Sichtschutz im Browser. Alle Dateien unter `docs/` sind technisch öffentlich abrufbar – bitte dort keine hochsensiblen Daten (z. B. Bankverbindungen oder Gesundheitsdaten) ablegen.

### 3. Live synchronisierte Dateien einsehen
- **Direkt auf GitHub:** Im Tab **Actions → Sync OneDrive & Deploy Pages → letzter Lauf** steht ganz oben in der **Summary** eine Tabelle mit allen veröffentlichten Dateien, Dateigrößen, Quelle (`OneDrive-Sync` / `Admin-Upload`) und Direktlinks.
- **Im Admin-Bereich:** Im Tab **Dokumente (`docs/`)**, inklusive Status der OneDrive-Verbindung und des letzten Sync-Laufs.
- **Im Repo:** [`SYNC-PROTOKOLL.md`](SYNC-PROTOKOLL.md) listet die veröffentlichten Dateien und einen Verlauf (neu / geändert / entfernt, Ausfälle der OneDrive-Verbindung). Der Workflow committet die Datei nur bei Änderungen und sonst einmal pro Woche als Lebenszeichen.

---

## Wartung der Sync-Verbindung & Fehlerbehebung

### Was passiert, wenn die OneDrive-Verbindung nicht funktioniert?
- Der Workflow übernimmt dann automatisch die **zuletzt veröffentlichten PDFs von der Live-Seite** (laut `docs/files.json`) und veröffentlicht trotzdem. Die Seite läuft also normal weiter, und Änderungen aus dem Admin-Bereich gehen weiterhin online.
- Ist auch der Live-Stand nicht abrufbar, bricht der Workflow ab, und die bisherige Seite bleibt unverändert online.
- Sichtbar wird der Ausfall im Admin-Bereich (Tab **Dokumente**), in der Summary des Workflow-Laufs und in `SYNC-PROTOKOLL.md`.

### Was passiert, wenn das OneDrive-Passwort geändert wird?
- **Der Sync aus OneDrive stoppt danach**, weil Microsoft beim Ändern des Passworts (oder der 2-Faktor-Einstellungen) aus Sicherheitsgründen sofort alle bestehenden OAuth-Refresh-Tokens ungültig macht.
- Die Website selbst läuft normal weiter (siehe oben), neue Änderungen aus OneDrive werden aber erst nach Erneuerung des Tokens wieder übernommen.
- **So erneuerst du die Verbindung (dauert ca. 1 Minute):**
  1. Am PC im Terminal ausführen und im Browser mit dem OneDrive-Konto neu anmelden:
     ```bash
     rclone config reconnect onedrive_michi:
     ```
  2. Den aktualisierten Inhalt der `rclone.conf` im GitHub-Repository-Secret **`RCLONE_CONFIG`** speichern (*Settings → Secrets and variables → Actions → `RCLONE_CONFIG`*, oder per CLI):
     ```bash
     gh secret set RCLONE_CONFIG --repo signormeyer/tsvbergrheinfeld < ~/.config/rclone/rclone.conf
     ```
  3. Im Admin-Bereich auf **„Sync jetzt starten“** klicken (oder im Tab **Actions → Sync OneDrive & Deploy Pages → Run workflow**) und prüfen, ob die Verbindung wieder als funktionierend angezeigt wird.

### Läuft die Sync-Verbindung automatisch ab?
Es gibt zwei Fristen, die man kennen sollte:
1. **Microsoft-Token-Ablauf (90-Tage-Regel / Token-Rotation):**  
   Microsoft lässt unbenutzte OAuth-Tokens nach 90 Tagen verfallen und erneuert Refresh-Tokens laufend. Da GitHub Actions das statische Secret `RCLONE_CONFIG` ohne Zusatz-Token nicht selbst überschreiben kann, kann die Verbindung nach einigen Monaten ablaufen.  
   **Empfohlene Lösung (wartungsfrei):** Einmalig ein zusätzliches Secret **`GH_SECRETS_PAT`** anlegen (Fine-grained Token nur für `tsvbergrheinfeld` mit *Secrets: Read and write*). Dann speichert der Workflow erneuerte OneDrive-Tokens automatisch selbst ins Secret zurück. *(Hinweis: Fine-grained GitHub-PATs haben maximal 1 Jahr Laufzeit und müssen danach einmal neu erzeugt werden.)*
2. **GitHub Actions 60-Tage-Inaktivität:**  
   Wenn in einem Repository **60 Tage lang kein Commit** stattfindet, pausiert GitHub zeitgesteuerte Cron-Workflows automatisch. Damit das nicht passiert, committet der Workflow mindestens einmal pro Woche `SYNC-PROTOKOLL.md`. Sollte der Zeitplan trotzdem pausiert sein, schaltet **„Sync jetzt starten“** im Admin-Bereich ihn wieder ein (alternativ: **Actions → Sync OneDrive & Deploy Pages → „Enable workflow“**).

Weitere Details zur ursprünglichen Einrichtung stehen in [ONEDRIVE-SYNC.md](ONEDRIVE-SYNC.md).
