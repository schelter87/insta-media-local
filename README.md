<p align="center">
  <img src="docs/logo.png" width="96" alt="Insta Media Local Logo">
</p>

<h1 align="center">Insta Media Local</h1>

<p align="center">
  <b>Lokaler Instagram-Medien-Downloader · Local Instagram media downloader</b><br>
  <a href="#-deutsch">🇩🇪 Deutsch</a> · <a href="#-english">🇬🇧 English</a>
</p>

<p align="center">
  <img src="docs/screenshot.jpg" width="760" alt="Screenshot">
</p>

---

## 🇩🇪 Deutsch

**Insta Media Local** ist ein kleines Tool, das auf deinem eigenen PC läuft. Du fügst den Link zu einem öffentlichen Instagram-Beitrag oder Reel ein, wählst die Bilder/Videos aus und lädst sie herunter – einzeln oder als ZIP. Im Hintergrund arbeitet [yt-dlp](https://github.com/yt-dlp/yt-dlp).

### Funktionen

- 📥 Beiträge, Karussells und Reels von **öffentlichen** Profilen laden
- ☑️ Einzelne Medien auswählen, mehrere werden automatisch als ZIP gepackt
- 🔒 Läuft komplett lokal: der Server hört nur auf `127.0.0.1`, kein Upload an fremde Server
- 💼 **Portable .exe** für Windows – keine Installation, kein Python nötig
- 🌐 Oberfläche auf Deutsch und Englisch – startet in der Systemsprache, umschaltbar per DE/EN-Schalter

### Schnellstart (Windows, portable .exe)

1. `InstaMediaLocal-vX.Y.Z.exe` (neueste Version) aus den [Releases](https://github.com/schelter87/insta-media-local/releases) herunterladen.
2. Doppelklicken. Der Browser öffnet sich automatisch unter `http://127.0.0.1:8765`.
3. Instagram-Link einfügen → **Beitrag laden** → Medien auswählen → **Auswahl herunterladen**.
4. Zum Beenden das schwarze Konsolenfenster schließen.

> Windows SmartScreen kann beim ersten Start warnen, weil die Datei nicht signiert ist. Dann auf **Weitere Informationen → Trotzdem ausführen** klicken.

### Start mit Python (Windows, macOS, Linux)

Voraussetzung: Python 3.9 oder neuer.

```bash
# Windows
start.bat

# macOS / Linux
chmod +x start.sh
./start.sh
```

Oder manuell:

```bash
python -m pip install -r requirements.txt
python server.py            # öffnet den Browser automatisch
python server.py --no-browser
```

Ist Port 8765 belegt, wird automatisch ein freier Port gewählt; die Adresse steht in der Konsole.

### Die .exe selbst bauen

```bash
python -m pip install -r requirements.txt pyinstaller
pyinstaller --clean --noconfirm InstaMediaLocal.spec
# Ergebnis: dist/InstaMediaLocal.exe (im Release: InstaMediaLocal-v<Version>.exe)
```

Automatisch: Ändert sich der Code auf `main`, baut die GitHub Action (`.github/workflows/build.yml`) die .exe und veröffentlicht sie als Release `v<Version>`. Die Version steht in `server.py` (`__version__`). Für ein neues Release die Version erhöhen und pushen.

### Hinweise

- Bitte nur Inhalte herunterladen, die dir gehören oder für die du die Erlaubnis hast. Beachte die Nutzungsbedingungen von Instagram und das Urheberrecht.
- Die App umgeht **keine** privaten Konten, Logins oder Zugriffsbeschränkungen.
- Instagram ändert seine Seite regelmäßig. Wenn nichts mehr geladen wird, hilft meist ein neueres yt-dlp: bei der Python-Variante `start.bat`/`start.sh` erneut ausführen, bei der .exe die neueste Version aus den Releases holen.

---

## 🇬🇧 English

**Insta Media Local** is a small tool that runs on your own computer. Paste a link to a public Instagram post or reel, pick the images/videos you want and download them – one by one or bundled as a ZIP. Under the hood it uses [yt-dlp](https://github.com/yt-dlp/yt-dlp).

### Features

- 📥 Download posts, carousels and reels from **public** profiles
- ☑️ Select individual media; multiple files are zipped automatically
- 🔒 Fully local: the server only listens on `127.0.0.1`, nothing is uploaded to third-party servers
- 💼 **Portable .exe** for Windows – no installation, no Python required
- 🌐 German and English interface – follows your system language, switchable via the DE/EN toggle

### Quick start (Windows, portable .exe)

1. Download `InstaMediaLocal-vX.Y.Z.exe` (latest version) from the [Releases](https://github.com/schelter87/insta-media-local/releases) page.
2. Double-click it. Your browser opens automatically at `http://127.0.0.1:8765`.
3. Paste an Instagram link → **Load post** → select media → **Download selection**.
4. To quit, close the black console window.

> Windows SmartScreen may show a warning on first launch because the file is not code-signed. Click **More info → Run anyway**.

### Run with Python (Windows, macOS, Linux)

Requirement: Python 3.9 or newer.

```bash
# Windows
start.bat

# macOS / Linux
chmod +x start.sh
./start.sh
```

Or manually:

```bash
python -m pip install -r requirements.txt
python server.py            # opens your browser automatically
python server.py --no-browser
```

If port 8765 is busy, a free port is picked automatically; the address is shown in the console.

### Build the .exe yourself

```bash
python -m pip install -r requirements.txt pyinstaller
pyinstaller --clean --noconfirm InstaMediaLocal.spec
# Output: dist/InstaMediaLocal.exe (in releases: InstaMediaLocal-v<version>.exe)
```

Automatically: whenever the code on `main` changes, the GitHub Action (`.github/workflows/build.yml`) builds the .exe and publishes it as release `v<version>`. The version lives in `server.py` (`__version__`). To ship a new release, bump it and push.

### Notes

- Only download content you own or have permission to use. Respect Instagram's Terms of Use and copyright.
- The app does **not** bypass private accounts, logins or access restrictions.
- Instagram changes its site regularly. If downloads stop working, a newer yt-dlp usually fixes it: re-run `start.bat`/`start.sh` for the Python version, or grab the latest .exe from Releases.

---

### Projektstruktur · Project structure

```
├── server.py               # lokaler Server / local server (yt-dlp)
├── index.html              # Weboberfläche / web UI
├── requirements.txt
├── start.bat / start.sh    # Start mit Python / run with Python
├── InstaMediaLocal.spec    # PyInstaller-Konfiguration / build config
├── version_info.txt        # Windows-Dateiinfo / exe file info
├── assets/                 # Icon & Logo
├── docs/                   # GitHub-Pages-Projektseite / project website
└── .github/workflows/      # automatischer .exe-Build / automatic exe build
```

### Lizenz · License

[MIT](LICENSE) © 2026 schelter87

yt-dlp ist ein eigenständiges Projekt unter der Unlicense. · yt-dlp is a separate project released under the Unlicense.
