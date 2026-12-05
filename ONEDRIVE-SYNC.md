# OneDrive → GitHub Pages Sync einrichten

Mit dem Workflow [.github/workflows/sync-onedrive-pages.yml](.github/workflows/sync-onedrive-pages.yml) werden alle PDFs aus einem festen OneDrive-Ordner automatisch alle **30 Minuten** (sowie bei jedem Push auf `main` oder per Hand) in den Unterordner `docs/` von GitHub Pages gespiegelt.

Dadurch verlinkt eure Website direkt auf echte `.pdf`-Dateien unter `signormeyer.github.io/tsvbergrheinfeld/docs/...` – ohne Android-App-Abfangen, ohne Login und ohne das Git-Repository mit großen PDF-Versionen aufzublähen.

---

## 1. Dedizierten OneDrive-Ordner anlegen

Legt in OneDrive einen **eigenen Ordner nur für die Website** an (z. B. `Handball/HandballNavigator-Web`).

> **Wichtig:** Alles in diesem Ordner wird öffentlich über GitHub Pages abrufbar. Legt dort nur PDFs ab, die wirklich für Eltern/Spieler/Verein öffentlich gedacht sind. Andere Dateitypen (z. B. `.xlsx`, `.docx`) und Dateien über `100 MB` werden vom Sync automatisch ignoriert.

---

## 2. `rclone.conf` einmalig lokal erstellen

Da GitHub Actions keinen Browser für die Microsoft-Anmeldung öffnen kann, erzeugt ihr die Konfiguration einmalig am eigenen PC mit [rclone](https://rclone.org/downloads/):

1. `rclone` installieren (Windows: `winget install Rclone.Rclone`, Linux: `sudo apt install rclone`, macOS: `brew install rclone`).
2. Im Terminal ausführen:
   ```bash
   rclone config
   ```
3. Schritt für Schritt wählen:
   - `n` (New remote)
   - Name: **`onedrive`**
   - Storage: **`Microsoft OneDrive`** (Nummer aus der Liste eingeben)
   - `client_id` & `client_secret`: leer lassen (Enter)
   - `Edit advanced config?`: `n`
   - `Use auto config?`: **`y`** → Im Browser mit dem Vereins-OneDrive anmelden
   - Drive-Typ wählen (meist `1` für *OneDrive Personal or Business*) und bestätigen (`y`), danach mit `q` beenden.
4. Den kompletten Inhalt der erzeugten `rclone.conf` kopieren:
   - **Windows (PowerShell):** `Get-Content "$env:APPDATA\rclone\rclone.conf"`
   - **Linux / macOS:** `cat ~/.config/rclone/rclone.conf`

*(Ihr könnt den Text direkt so kopieren – oder Base64-kodiert einfügen, der Workflow unterstützt beides.)*

---

## 3. GitHub Secrets & Variables setzen

Öffnet im Repo **Settings → Secrets and variables → Actions**:

1. **Tab „Secrets“ → New repository secret:**
   - Name: `RCLONE_CONFIG`
   - Secret: der komplette Inhalt eurer `rclone.conf`
2. **Tab „Variables“ → New repository variable:**
   - Name: `ONEDRIVE_SOURCE_PATH`
   - Value: `onedrive:Handball/HandballNavigator-Web` *(Pfad passend zu eurem Ordner aus Schritt 1; Standard ohne Variable ist `onedrive:HandballNavigator`)*
3. **Optional (empfohlen für Dauerbetrieb) – Tab „Secrets“ → `GH_SECRETS_PAT`:**
   - Microsoft erneuert OAuth-Refresh-Tokens regelmäßig. Damit `RCLONE_CONFIG` nicht nach einigen Monaten abläuft, könnt ihr unter GitHub **Settings → Developer settings → Personal access tokens → Fine-grained tokens** ein Token erstellen:
     - Repository access: *Only select repositories* → `tsvbergrheinfeld`
     - Repository permissions → **Secrets: Read and write**
   - Dieses Token als Secret **`GH_SECRETS_PAT`** speichern. Sobald `rclone` das OneDrive-Token auffrischt, aktualisiert der Workflow `RCLONE_CONFIG` automatisch selbst.

---

## 4. GitHub Pages auf „GitHub Actions“ umstellen

Öffnet im Repo **Settings → Pages**:
- Unter **Build and deployment → Source** von *Deploy from a branch* auf **`GitHub Actions`** umstellen.

---

## 5. Ersten Test-Lauf starten

1. Im Repo auf den Tab **Actions → Sync OneDrive & Deploy Pages → Run workflow** klicken.
2. Im Log des Schritts *Sync PDFs from OneDrive into _site/docs* prüfen, ob eure PDFs gelistet werden.
3. Danach ist z. B. `TSV-Berch_Trainingszeiten.pdf` direkt erreichbar unter:
   `https://signormeyer.github.io/tsvbergrheinfeld/docs/TSV-Berch_Trainingszeiten.pdf`
   und über die Test-Kachel **`Trainingszeiten.pdf - OneDrive-Sync (docs/)`** in `HandballNavigator-Vereinsbereichtest.html`.

---

## Hinweis zum Hochladen von `.github/workflows/` im Browser

Falls ihr die Dateien ohne `git push` direkt über die GitHub-Weboberfläche anlegt:
- Normale Dateien (`HandballNavigator-Vereinsbereichtest.html`, `ONEDRIVE-SYNC.md`) könnt ihr wie gewohnt per **Add file → Upload files** hochladen.
- Für `.github/workflows/sync-onedrive-pages.yml` klickt auf **Add file → Create new file**, tippt als Dateinamen exakt `.github/workflows/sync-onedrive-pages.yml` ein (GitHub legt die Unterordner automatisch an) und fügt den Inhalt ein.
