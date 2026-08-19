# TikTok Audit Tool 🎬📊

A Python tool designed to extract full metadata, determine exact creation/upload timestamps, download video files (HD no-watermark or watermarked), and generate formal **PDF Evidence Reports** in **English** or **Spanish**.

This tool is ideal for administrative, audit, HR, or forensic procedures where verifying the exact time and date a TikTok video was recorded or posted is critical.

---

## 🌟 Key Features

- **Interactive CLI & Command Line Modes**: Easy-to-use step-by-step menu or direct terminal flags.
- **Bilingual Support (English & Spanish)**: Choose the language for both interactive prompt menus and generated PDF reports.
- **Dual Timestamp Verification**:
  1. **Server Upload Timestamp**: Extracted from official server metadata.
  2. **64-bit Snowflake ID Bit-Shift Timestamp**: Extracted directly from the TikTok Video ID (`video_id >> 32`) to establish the exact second the video draft was created on the recording device.
- **Video Downloader**: Downloads HD no-watermark MP4 videos (or watermarked versions).
- **JSON Metadata Export**: Saves full raw metadata (metrics, author details, music, dates, region) into a structured JSON file.
- **PDF Report Generation**: Uses ReportLab to generate clean, professional PDF reports featuring formatted tables and technical evidence notes. Uses clean file basenames instead of long path routes.

---

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/tiktok-audit-tool.git
cd tiktok-audit-tool
```

### 2. Create & Activate Virtual Environment

**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

**On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🚀 Usage

### 1. Interactive Menu Mode (Recommended)

Simply run the script without any arguments:

```bash
python tiktok_audit_tool.py
```

The script will prompt you through:
1. **Language Selection**: `1. English` or `2. Español`.
2. **TikTok Video URL**: Input the URL (standard or shortened link).
3. **Video Download Option**: Download MP4 video (`y/n`).
4. **Watermark Option**: Download HD original (`n`) or watermarked (`y`).
5. **Output Folder**: Set destination directory (default: `downloads`).
6. **PDF Generation**: Generate PDF report (`y/n`).

---

### 2. Command-Line (CLI) Flag Mode

You can also bypass the menu by providing flags:

**Run in Spanish:**
```bash
python tiktok_audit_tool.py "https://www.tiktok.com/@username/video/1234567890123456789" -l es -o "evidence_folder"
```

**Run in English:**
```bash
python tiktok_audit_tool.py "https://www.tiktok.com/@username/video/1234567890123456789" -l en -o "evidence_folder"
```

#### Available CLI Options:
| Flag | Short | Description |
|---|---|---|
| `--lang` | `-l` | Language for menu and PDF report (`en` or `es`) |
| `--output-dir` | `-o` | Output directory path |
| `--no-video` | | Skip downloading video file |
| `--watermark` | | Download watermarked version instead of HD |
| `--no-pdf` | | Skip PDF report generation |

---

## 📂 Project Structure

```
tiktok-audit-tool/
│
├── tiktok_audit_tool.py # Main application script
├── requirements.txt     # Python dependencies (requests, reportlab)
├── .gitignore           # Git ignore file (excludes downloads, PDFs, venv)
└── README.md            # Documentation
```

---

## 🔬 How Timestamp Verification Works

TikTok Video IDs are generated using a 64-bit Snowflake-like algorithm. 
By shifting the 64-bit ID integer by 32 bits (`video_id >> 32`), we derive the Unix timestamp corresponding to the exact second when the video draft was created on the device.

Comparing the **Bit-Shift Creation Time** against the **Server Upload Time** provides undeniable proof of the recording window.

---

## 📄 License & Legal Notice

This project is licensed under the [MIT License](LICENSE).

This tool is created for legitimate administrative, forensic, audit, and educational purposes. Ensure compliance with local privacy laws and terms of service when gathering digital evidence.
