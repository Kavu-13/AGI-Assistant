# 🤖 AGI Assistant — Local AI that Watches, Understands, and Acts 🧠  

**A full local-first AI automation assistant** built for the **"The AGI Assistant Hackathon"**.  
It performs the complete pipeline — **Observe → Understand → Act** — 100% offline.  

---

## 🎥 Demo & Downloads  

[![🎬 Watch Demo Video](https://img.shields.io/badge/🎬_Demo_Video-Watch-red?style=for-the-badge)](https://github.com/Kavu-13/AGI-Assistant/blob/main/Demo.mp4)
[![⬇️ Download Executable](https://img.shields.io/badge/⬇️_Download-Executable-blue?style=for-the-badge)](https://github.com/Kavu-13/AGI-Assistant/releases/tag/v1.0)

---

## ✨ Key Features  

### 🧩 [Observe] — *Screen & Audio Capture*  
- Multi-threaded **AI Dashcam** using `mss` for screen recording.  
- Real-time audio listener via `sounddevice`.  
- Hotkey activation (`Left Ctrl`) for instant commands.  

### 🧠 [Understand] — *Local Intelligence*  
- **Audio-to-Text:** `faster-whisper` for fast, offline transcription.  
- **Screen-to-Text:** `pytesseract` (Tesseract OCR) to read on-screen content.  
- **Intent Parsing:** `mistral` via Ollama generates structured JSON action plans.  

### ⚙️ [Act] — *Desktop Automation*  
- Executes AI-generated plans using `pyautogui`.  
- **Robust Image Recognition:** `opencv-python` matches icons/buttons on screen.  
- Handles multi-step actions from structured JSON output.  

---

## 🏆 Bonus Objectives Implemented  

✅ **Local LLM:** Runs Mistral (7B) fully offline via Ollama.  
✅ **Privacy-First:** No cloud calls; all data stays on your machine.  
✅ **Visual Dashboard:** Tkinter UI showing automation workflow.  
✅ **Smart Storage:** `data_manager.py` auto-cleans old screenshots and audio.  

---

## 🧠 LLM Journey — From phi3:mini to mistral  

**Challenge:**  
`phi3:mini` was fast but produced inconsistent or malformed JSON.  

**Solution:**  
1. Added a custom `extract_json_block()` function to safely parse LLM output.  
2. Upgraded to **mistral**, which gave reliable, clean JSON action plans —  
   dramatically improving stability and automation accuracy.  

---

## 🛠️ Architecture Overview  

The app is divided into **three modular components**:  

| Module | File | Description |
|--------|------|-------------|
| 👁️ Observer | `src/observer.py` | Captures screen and audio in real-time |
| 🧠 Interpreter | `src/interpreter.py` | Transcribes voice, reads screen text, and generates action plans |
| ✋ Actor | `src/actor.py` | Executes the generated automation commands |

---

## 🚀 Getting Started  

### ✅ Prerequisites  

- Python 3.8+  
- Ollama installed locally  
- Tesseract OCR installed  
- (Optional) Git for version control  

---

## 🧩 1. Clone the Repository  

```bash
git clone https://github.com/Kavu-13/AGI-Assistant.git
cd AGI-Assistant
```

## 2. Backend Setup
```bash
# Create a virtual environment
python -m venv venv

# Activate it
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 3. Install Required Tools
```bash
ollama pull mistral
winget install -e --id UB-Mannheim.TesseractOCR
```

## 🧩 4. Run the Application

### 🅰️ Option A — From Executable
1. **Download** `main.exe` from the [latest GitHub Release](https://github.com/Kavu-13/AGI-Assistant/releases/latest)  
2. **Ensure** Ollama is running and the **Mistral** model is available.  
3. **Run** the `main.exe` file to launch the AGI Assistant.

---

### 🅱️ Option B — From Source
1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/AGI-Assistant.git
   cd AGI-Assistant
   ```
2. Run the Python script:
   ```bash
   python main.py
