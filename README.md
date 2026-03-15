# ⬡ DV ShieldPi
### Raspberry Pi Security Hardening Assistant

> A professional Python desktop application for auditing, hardening, documenting, and reporting on Raspberry Pi security.

---

## ✦ Features

| Module | Description |
|---|---|
| **Dashboard** | Live system overview, security score, quick actions |
| **SSH Connection** | Connect via password or SSH key, save profiles |
| **Remote Terminal** | Execute commands, quick-command buttons, history, export |
| **Security Checks** | 25+ automated checks with OK / WARNING / CRITICAL classification |
| **Lynis Audit** | Install, run quick/full Lynis audits, parse warnings & suggestions |
| **Before / After** | Save baseline, compare after hardening, visual diff table |
| **Reports** | Generate PDF & DOCX reports, export command logs |
| **History** | Browse all sessions, audits, and commands with search |
| **Settings** | Analyst profile, export path, preferences |

---

## ✦ Installation

### 1. Clone / download the project

```bash
git clone <your-repo-url>
cd DV_ShieldPi
```

### 2. Create virtual environment (recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run

```bash
python main.py
```

---

## ✦ Requirements

```
customtkinter>=5.2.0
paramiko>=3.4.0
fpdf2>=2.7.9
python-docx>=1.1.0
matplotlib>=3.8.0
cryptography>=42.0.0
Pillow>=10.0.0
```

Python **3.10+** required.

---

## ✦ How to use

### Quick Start

1. Launch the app with `python main.py`
2. Go to **⚡ Connection** and enter your Raspberry Pi's IP, username, and password
3. Click **Connect**
4. Go to **🛡 Security Checks** → click **Run All Checks**
5. Click **Save as Baseline**
6. Apply your hardening changes on the Pi
7. Run checks again
8. Go to **⇄ Before/After** to see what improved
9. Go to **📄 Reports** → Generate PDF

### Lynis Audit

- Go to **🔍 Lynis Audit**
- Enter your sudo password
- Click **Check Lynis** — if not installed, click **Install Lynis**
- Click **Quick Audit** or **Full Audit**

---

## ✦ Project Structure

```
DV_ShieldPi/
├── main.py                  ← Entry point
├── requirements.txt
├── config/
│   └── settings.json
├── data/
│   ├── database.db          ← SQLite (auto-created)
│   ├── reports/             ← Generated PDFs and DOCX
│   ├── logs/
│   └── baselines/
└── src/
    ├── gui/
    │   ├── app.py           ← Main window + sidebar
    │   └── frames/          ← One file per screen
    ├── core/
    │   ├── ssh_manager.py
    │   ├── security_checks.py
    │   ├── lynis_runner.py
    │   └── report_generator.py
    ├── services/
    │   └── database_service.py
    └── utils/
        └── constants.py     ← Colors, fonts, check definitions
```

---

## ✦ Ethical Use

This tool is designed **exclusively for defensive security auditing** on systems you own or have **explicit written authorization** to test.

Unauthorized access to computer systems is illegal and unethical.

---

## ✦ Built With

- **Python 3.10+**
- **CustomTkinter** — Modern dark UI
- **Paramiko** — SSH connections
- **FPDF2** — PDF generation
- **python-docx** — Word document generation
- **SQLite3** — Local storage

---

*DV ShieldPi — Defensive security tool for educational and professional use.*
