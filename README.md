# 🕵️‍♂️ CyberSec Image OSINT Tool

A high-performance Desktop application designed for cybersecurity investigators and OSINT analysts. This tool combines **EXIF Metadata Analysis**, **GPT-4o Vision Geolocation**, and **Anonymous Reverse Image Searching** into a single, sleek dashboard.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-orange?style=for-the-badge)
![OpenAI](https://img.shields.io/badge/AI-GPT--4o_Vision-green?style=for-the-badge&logo=openai)

---

## 🚀 Features

### 1. 📍 Precision Geolocation (GPT-4o)
- Leverages the power of **OpenAI's GPT-4o Vision** to analyze background details.
- Identifies architectural styles, vegetation, road markings, and landmarks.
- Provides a detailed reasoning breakdown for the predicted location.

### 2. 🔍 Anonymous Reverse Search
- Generates secure search links for **Google Lens**, **Yandex Images**, and **Bing Visual Search**.
- Built for anonymity: Provides direct portals to avoid automated scraping detection and IP flagging.

### 3. 📝 EXIF Metadata Extraction
- Instant extraction of `Camera Model`, `Original Timestamp`, and `Software`.
- **GPS Extraction:** Automatically detects embedded latitude/longitude and generates a clickable Google Maps link.

---

## 🛠️ Installation

### Prerequisites
- Python 3.10+
- `tkinter` installed on your system:
  - **Linux (Debian/Ubuntu):** `sudo apt install python3-tk`
  - **Linux (Fedora/CentOS):** `sudo dnf install python3-tkinter`

### Setup
1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/image-osint-tool.git
   cd image-osint-tool
   ```

2. **Create a Virtual Environment:**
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

1. **Launch the App:**
   ```bash
   python app.py
   ```
2. **Configure API:** Paste your OpenAI API Key into the dashboard.
3. **Analyze:** 
   - Upload an image.
   - Check the **EXIF** tab for metadata.
   - Run the **Geolocation** tab for AI analysis.
   - Use the **Reverse Search** tab to find the image online.

---

## 🛡️ Security & Privacy
- **Anonymous Search:** This tool generates links to open search engines in your own browser. For maximum security, use this tool behind a VPN or through a proxy-enabled browser.
- **Local Processing:** EXIF extraction and GUI rendering happen entirely on your machine.
- **Secure API usage:** Your OpenAI key is only used to communicate with OpenAI's official API and is not logged or stored locally.

---

## ⚖️ Disclaimer
This tool is for educational and authorized OSINT/Cybersecurity research purposes only. The developers are not responsible for any misuse of this software.

---

## 📜 License
MIT License. Content and code are free for use and modification.
