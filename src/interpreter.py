from faster_whisper import WhisperModel
import pytesseract
from PIL import Image
import glob
import os
import requests
import json
import re 
import sys
import config

def get_tesseract_path():
    if getattr(sys, 'frozen', False):
        # We are running in a bundle (e.g., .exe)
        base_path = sys._MEIPASS
    else:
        # We are running in a normal Python environment
        base_path = os.path.abspath(".")

    return os.path.join(base_path, 'Tesseract-OCR', 'tesseract.exe')

# Set the tesseract command path
pytesseract.pytesseract.tesseract_cmd = get_tesseract_path()

# --- Initialize models once ---
try:
    print("Loading Whisper model...")
    whisper_model = WhisperModel(
        config.WHISPER_MODEL_SIZE, 
        device=config.WHISPER_DEVICE, 
        compute_type=config.WHISPER_COMPUTE_TYPE
    )
    print("Whisper model loaded.")
except Exception as e:
    print(f"Error loading Whisper model: {e}")
    whisper_model = None



def transcribe_audio(audio_path):
    if not whisper_model:
        print("Whisper model not available.")
        return "Error: Whisper model not loaded."
        
    try:
        segments, info = whisper_model.transcribe(audio_path, beam_size=5)
        transcription = " ".join([seg.text for seg in segments])
        print(f"Transcription: {transcription}")
        return transcription.strip()
    except Exception as e:
        print(f"Error during transcription: {e}")
        return ""

def ocr_latest_screen(capture_folder=config.SCREENSHOT_FOLDER):
    try:
        list_of_files = glob.glob(f'{capture_folder}/*.png')
        if not list_of_files:
            return "No screenshots found."
            
        latest_file = max(list_of_files, key=os.path.getctime)
        
        img = Image.open(latest_file)
        screen_text = pytesseract.image_to_string(img)
        # Limit the snippet to avoid flooding the console/prompt
        print(f"Screen Text (snippet): {screen_text[:200]}...")
        return screen_text
    except Exception as e:
        print(f"Error during OCR: {e}")
        return ""


def extract_json_block(text):
    """
    Finds the first and last curly brace and extracts the text between them.
    This helps clean up responses where the LLM adds text before or after the JSON.
    """
    # Find the first '{'
    start_index = text.find('{')
    # Find the last '}'
    end_index = text.rfind('}')
    
    if start_index == -1 or end_index == -1 or end_index < start_index:
        print(f"Could not find valid JSON block in: {text}")
        return None
        
    # Extract the JSON block
    json_str = text[start_index:end_index+1]
    return json_str


def get_workflow_from_llm(transcribed_audio, screen_text):
    """
    Sends context to the local LLM and gets a structured JSON action plan.
    This prompt is now stricter.
    """
    prompt = f"""
    You are a desktop automation AI. Your *only* output must be a single, valid JSON object.
    Do not add any text before or after the JSON.
    
    Observe the user's command and the screen text, then generate a precise JSON action plan.
    
    User command: "{transcribed_audio}"
    
    Text on screen:
    ---
    {screen_text[:1000]}
    ---
    
    Generate an "action_plan" in structured JSON.
    Use ONLY these commands:
    - {{ "command": "click", "target_image": "image_name.png" }}
    - {{ "command": "type", "text": "..." }}
    - {{ "command": "press", "key": "..." }} (e.g., "enter", "ctrl+s", "tab")
    
    If no automation is possible, return an empty plan.
    Your response must start with {{ and end with }}.
    
    JSON Response:
    """
    
    payload = {
        "model": config.LOCAL_LLM_MODEL,
        "prompt": prompt,
        "format": "json", # We still ask for JSON, but will clean it just in case
        "stream": False
    }
    
    print("Querying local LLM...")
    try:
        response = requests.post(config.OLLAMA_API_URL, json=payload, timeout=20.0)
        response.raise_for_status() 
        
        response_data = response.json()
        raw_response_str = response_data.get("response")
        
        if not raw_response_str:
            print("LLM returned an empty response.")
            return None
        
        # --- THIS IS THE FIX ---
        # It cleans the LLM's rambling response
        action_plan_str = extract_json_block(raw_response_str)
        if not action_plan_str:
            print(f"LLM returned invalid JSON (after cleaning): {raw_response_str}")
            return None
            
        workflow_json = json.loads(action_plan_str)
        print("--- AI Action Plan Received ---")
        print(json.dumps(workflow_json, indent=2))
        print("-------------------------------")
        return workflow_json
        
    except requests.exceptions.ConnectionError:
        print("\n*** ERROR: Could not connect to Ollama. ***")
        return None
    except json.JSONDecodeError:
        print(f"Fatal Error: Could not decode JSON from LLM: {action_plan_str}")
        return None
    except Exception as e:
        print(f"Error querying LLM: {e}")
        return None


def handle_new_task(audio_path, ui_queue):
    """
    The main function for this module.
    It's called by the observer, runs the pipeline, and puts the result in the UI queue.
    """
    print("Interpreter handling new task...")
    
    # Step 3
    transcription = transcribe_audio(audio_path)
    if not transcription or all(c in ' .?!,' for c in transcription):
        print(f"No meaningful transcription ('{transcription}'), aborting task.")
        return
        
    screen_text = ocr_latest_screen()
    if "No screenshots" in screen_text or not screen_text.strip():
        print("No meaningful screen text found, aborting task.")
        return

    # Step 4/5
    action_plan = get_workflow_from_llm(transcription, screen_text)
    
    if action_plan:
        # Step 7: Send the result to the UI
        ui_queue.put(action_plan)
    else:
        print("No action plan generated.")