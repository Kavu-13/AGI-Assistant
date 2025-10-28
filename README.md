AGI Assistant Hackathon Submission

This project is a working prototype for the "The AGI Assistant" hackathon. It is a desktop-based AI assistant that runs 100% locally on the user's system, fulfilling the complete "Observe $\rightarrow$ Understand $\rightarrow$ Act" pipeline.

The assistant actively listens for a voice command, observes the user's screen, understands their intent, and then automates the requested desktop task.

Core Pipeline Architecture (Observe -> Understand -> Act)

The application is built on a multithreaded Python architecture, with a core logic separated into three main components:

1. [Observe] - src/observer.py

This is the "eyes and ears" of the assistant.

Screen: Runs a background thread using mss to continuously capture screenshots (the "AI Dashcam").

Audio: Runs a second thread using pynput and sounddevice to listen for a hotkey (Left Ctrl). When the key is held, it records the user's voice and saves it as a .wav file.

Trigger: Once the audio is saved, it triggers the interpreter to analyze the new data.

2. [Understand] - src/interpreter.py

This is the "brain" of the assistant.

Transcribe: It receives the .wav file path and uses faster-whisper to perform local, high-quality speech-to-text.

See: It grabs the latest screenshot and uses pytesseract (Tesseract OCR) to read all the text currently on the user's screen.

Reason: It bundles the user's transcription (e.g., "Click the notepad icon") and the screen text into a prompt, then sends it to a local LLM (Ollama).

Clean: It receives the JSON response from the LLM and runs it through a helper function (extract_json_block) to strip away any "garbage" or malformed text.

Send: It passes the final, clean JSON action plan to the UI.

3. [Act] - src/actor.py

This is the "hands" of the assistant.

Receive: It is triggered when the user clicks the "Run Automation" button in the UI.

Parse: It reads the JSON plan and is built to be flexible. It can correctly parse multiple formats, including nested lists ("action_plan": [...] or "actions": [...]) and simple, single-command objects ({ "command": "type", ... }).

Execute: It uses pyautogui to execute the commands. For click commands, it uses opencv-python to perform robust, confidence-based image recognition to find the button/icon on the screen.

The LLM Journey: From phi3:mini to mistral

A major part of this challenge was finding a local LLM that was both lightweight and capable of following strict instructions.

The Initial Problem

We initially started with the phi3:mini model. While it was fast, we immediately hit a wall: it struggled with strict JSON formatting. It would often "hallucinate" and add non-JSON "rambling" or garbage text to its responses, making them impossible to parse.

A real (and broken) response from phi3:mini:

{
  "action_plan": [
    {
      "command": "click",
      "target_image": "notepad_icon.png"
    },
    {
      "command hallucinogenic substances such as...": "" // <-- BROKEN!
    }
  ]
}


The Solution: A Two-Part Fix

This led to a key architectural decision:

Code Fix (Resilience): We first made the interpreter.py script more robust by adding a function, extract_json_block. This function finds the first { and last } in the LLM's response, stripping away any text before or after the JSON block. This solved the parsing crashes.

Model Fix (Reliability): The core issue remained: the model was unreliable. We upgraded the LLM to mistral (the 7B model). The result was night and day. mistral proved to be far more capable of following the strict JSON-only prompt. It consistently provided clean, valid, and logical automation plans, solving the hallucination problem and making the entire pipeline stable and reliable.

How to Run This Project

1. Prerequisites (Install this software first)

Install Ollama:

Download and run the Ollama installer.

Run Ollama.

Pull the mistral Model:

Open your terminal and run:

ollama pull mistral


Install Tesseract-OCR:

Install Tesseract using the winget command:

winget install -e --id UB-Mannheim.TesseractOCR


Note: The app is currently hard-coded in src/interpreter.py to find Tesseract at C:\Program Files\Tesseract-OCR\tesseract.exe. If you install it elsewhere, please update this path.

2. Python Environment Setup

Clone the repository:

git clone [your-repo-url]
cd AGI-Assistant


Install Python dependencies:

This will install all required libraries, including pyautogui, faster-whisper, pytesseract, sounddevice, mss, and the critical opencv-python for image recognition.

pip install -r requirements.txt


3. Execution

Run the App:

python main.py


Give a Command:

The "AGI Assistant" UI will appear.

Press and hold the Left Ctrl key and speak a command (e.g., "Open Notepad and type 'hello'").

Release the key.

Automate:

The UI will update with the JSON plan from the mistral LLM.

Make sure the target icon (e.g., notepad_icon.png) is visible on your screen.

Click the "Run Automation" button.

The assistant will take over your mouse and keyboard to execute the task.