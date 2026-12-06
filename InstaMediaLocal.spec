# PyInstaller spec – builds a single portable InstaMediaLocal.exe
# Usage:  pyinstaller --clean --noconfirm InstaMediaLocal.spec
from PyInstaller.utils.hooks import collect_submodules

hiddenimports = collect_submodules("yt_dlp")

a = Analysis(
    ["server.py"],
    pathex=[],
    binaries=[],
    datas=[
        ("index.html", "."),
        ("assets/icon.ico", "assets"),
        ("assets/logo.webp", "assets"),
    ],
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "unittest", "pydoc_data"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="InstaMediaLocal",
    icon="assets/icon.ico",
    version="version_info.txt",
    debug=False,
    strip=False,
    upx=False,
    console=True,  # the console window is the "server" – closing it quits the app
    onefile=True,
)
