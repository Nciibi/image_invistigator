# 🕵️‍♂️ CyberSec Image OSINT Tool

A high-performance Desktop application designed for cybersecurity investigators and OSINT analysts. This tool combines **Advanced EXIF Metadata Analysis**, **GPT-4o Vision Geolocation**, and **Multi-Engine Reverse Image Searching** into a single, professional dashboard.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-orange?style=for-the-badge)
![OpenAI](https://img.shields.io/badge/AI-GPT--4o_Vision-green?style=for-the-badge&logo=openai)

---

## 🚀 Key Features

### 1. � Advanced EXIF Core (Powered by Pillow & Piexif)
- **Deep Extraction:** Professional-grade metadata analysis, displaying all standard and custom EXIF tags in high-accuracy tables.
- **GPS Forensics:** Automatic DMS to Decimal conversion with integrated Google Maps linking.
- **Metadata Editor:** Modify existing tags, strip sensitive GPS coordinates, or clear all metadata for privacy.
- **Custom Headers:** Create and inject new EXIF data into images that have none.

### 2. 🔍 Multi-Engine OSINT Search
- **High-Accuracy Ports:** Direct, anonymous links for **Google Lens**, **Yandex Images**, **Bing Visual Search**, **TinEye**, **PimEyes**, **Baidu**, and **Sogou**.
- **Privacy First:** Designed for manual upload/paste to prevent automated detection and maintain investigator anonymity.

### 3. � GPT-4o Vision Geolocation
- Leverages **OpenAI's GPT-4o Vision** to analyze visual clues (architecture, vegetation, signs, sun position).
- Provides a detailed OSINT reasoning breakdown and predicted geolocation.

### 4. 📥 One-Click Image Import
- Paste an image URL to download it directly into the tool for instant forensic analysis.

---

## 🛠️ Installation

### Prerequisites
- Python 3.10+
- `tkinter` installed on your system:
  - **Linux (Debian/Ubuntu):** `sudo apt install python3-tk`
  - **Linux (Fedora/CentOS):** `sudo dnf install python3-tkinter`

### Setup
1. **Clone & Enter:**
   ```bash
   git clone https://github.com/Nciibi/image_invistigator.git
   cd image_invistigator
   ```

2. **Virtual Environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 🖥️ Usage

1. **Launch Dashboard:**
   ```bash
   python app.py
   ```
2. **Analysis Workflow:**
   - **Upload/Download:** Select a local file or paste an image URL.
   - **EXIF & GPS:** View detailed forensic headers and modify them using the **Modify EXIF** button.
   - **Reverse Search:** Click any search engine button to perform manual OSINT verification.
   - **AI Geolocation:** Enter an OpenAI API key and click **Run** for visual analysis.

---

## 🛡️ Security & Privacy
- **Anonymous Search:** The tool performs passive link generation to avoid browser fingerprinting and scraper detection.
- **Forensic Integrity:** Metadata modifications generate new `*_modified.jpg` files, preserving your original source images.
- **Local First:** All image processing and header manipulation occur locally on your machine.

---

## ⚖️ Disclaimer
This tool is for educational and authorized OSINT/Cybersecurity research purposes only. The developers are not responsible for any misuse.

---

## 📜 License
MIT License.
