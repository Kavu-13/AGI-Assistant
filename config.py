# --- General Settings ---
APP_NAME = "AGI Assistant"

# --- Observer Settings ---
SCREENSHOT_INTERVAL = 2.0  # Seconds between screenshots
SCREENSHOT_FOLDER = "temp_data/screenshots"
AUDIO_FOLDER = "temp_data/audio_clips"
AUDIO_TEMP_FILE = f"{AUDIO_FOLDER}/temp_audio.wav"
AUDIO_SAMPLE_RATE = 48000
AUDIO_CHANNELS = 2

# --- Interpreter Settings ---
OLLAMA_API_URL = "http://localhost:11434/api/generate"
LOCAL_LLM_MODEL = "mistral"  # Model you pulled with 'ollama pull mistral'
WHISPER_MODEL_SIZE = "small.en" # Model for local transcription
WHISPER_COMPUTE_TYPE = "int8"
WHISPER_DEVICE = "cpu"

# --- Actor Settings ---
ASSETS_FOLDER = "assets/button_templates"
AUTOMATION_DELAY = 1.0  # Seconds to wait between automation steps
PYAUTOGUI_CONFIDENCE = 0.8 # Confidence for image matching

# --- Data Manager Settings ---
MAX_DATA_AGE_SECONDS = 3600  # 1 hour
CLEANUP_INTERVAL_SECONDS = 600 # 10 minutes