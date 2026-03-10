# Construction Manager Pro — Setup & Packaging Guide

## Project Structure
```
construction_app/
├── main.py              ← Main application (UI)
├── database.py          ← SQLite database (persistent storage)
├── export_utils.py      ← PDF & Excel export engine
├── requirements.txt     ← Python dependencies
├── construction_app.spec← PyInstaller build config
└── README.md            ← This file
```

---

## STEP 1 — Install Python (if not installed)
Download Python 3.11+ from https://www.python.org/downloads/
✅ Check "Add Python to PATH" during installation

---

## STEP 2 — Install Dependencies

Open Command Prompt (cmd) and run:
```bash
cd path\to\construction_app
pip install -r requirements.txt
```

Individual installs:
```bash
pip install reportlab openpyxl pillow
```

---

## STEP 3 — Run the App (Development)
```bash
python main.py
```

---

## STEP 4 — Build Windows .EXE

### Install PyInstaller:
```bash
pip install pyinstaller
```

### Build single EXE:
```bash
cd construction_app
+
```

Or one-command build:
```bash
pyinstaller --onefile --windowed --name="ConstructionManagerPro" main.py
```

### Output:
- EXE will be at: `dist\ConstructionManagerPro.exe`
- Double-click to run — no Python needed on target machine!

### (Optional) Add icon:
```bash
pyinstaller --onefile --windowed --icon=icon.ico --name="ConstructionManagerPro" main.py
```

---

## STEP 5 — Build Android .APK (Mobile)

The mobile version uses **Kivy + Buildozer** (Linux required for building).

### Option A — Use GitHub Actions (Easiest, no Linux needed):
1. Push your project to GitHub
2. Use the kivy-buildozer-action
3. Download APK from GitHub Actions artifacts

### Option B — WSL (Windows Subsystem for Linux):
```bash
# Install Buildozer inside WSL
sudo apt-get update
sudo apt-get install -y git zip unzip openjdk-11-jdk python3-pip
pip3 install buildozer cython

# Initialize buildozer
buildozer init

# Edit buildozer.spec — set:
#   title = Construction Manager Pro
#   package.name = constructionpro
#   package.domain = org.construction
#   requirements = python3,kivy,sqlite3

# Build APK
buildozer android debug
```

### Note on Android Version:
The Android APK uses **KivyMD** (Material Design for Kivy) which provides a 
similar feature set. The SQLite database works identically on Android and 
stores data in the app's private storage (/data/data/org.construction.constructionpro/).

---

## Data Persistence (Both Platforms)

### Windows EXE:
- Database: `C:\Users\YourName\AppData\Roaming\ConstructionPro\construction.db`
- Exports: `C:\Users\YourName\Documents\ConstructionPro_Exports\`
- Data survives: app close ✅, Windows restart ✅, updates ✅

### Android APK:
- Database: `/data/data/org.construction.constructionpro/files/construction.db`
- Data survives: app close ✅, phone restart ✅, battery pull ✅

---

## Features Summary

| Feature | Windows EXE | Android APK |
|---------|-------------|-------------|
| Add Employees | ✅ | ✅ |
| Attendance Tracking | ✅ | ✅ |
| Driver Fuel Log | ✅ | ✅ |
| Material Register | ✅ | ✅ |
| GST Billing | ✅ | ✅ |
| PDF Export | ✅ | ✅ |
| Excel Export | ✅ | ✅ |
| Data Persistence | ✅ | ✅ |
| Offline (No Internet) | ✅ | ✅ |

---

## Troubleshooting

**"No module named tkinter"** → Reinstall Python with "tcl/tk" option checked

**"No module named reportlab"** → Run: `pip install reportlab`

**"No module named openpyxl"** → Run: `pip install openpyxl`

**EXE is too large?** → Normal. Single-file EXE bundles Python + all libraries (~30-60 MB)

**PDF/Excel not opening?** → Files are saved to Documents\ConstructionPro_Exports\

---

## Export Locations
- PDF & Excel files are automatically saved to:
  `C:\Users\[YourName]\Documents\ConstructionPro_Exports\`
- The app opens the file automatically after export on Windows
