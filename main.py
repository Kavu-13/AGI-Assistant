import threading
import os
import config

from src import observer, data_manager
from ui import app as ui_app

# --- Global Stop Event for all threads ---
stop_event = threading.Event()

def main():
    print(f"Starting {config.APP_NAME}...")
    
    # --- 1. Create necessary directories ---
    os.makedirs(config.SCREENSHOT_FOLDER, exist_ok=True)
    os.makedirs(config.AUDIO_FOLDER, exist_ok=True)
    os.makedirs(config.ASSETS_FOLDER, exist_ok=True)
    
    # --- 2. Start Background Threads ---
    
    # Thread for Screen Capture (Observer)
    screen_capture_thread = threading.Thread(
        target=observer.start_screen_capture, 
        args=(stop_event,), 
        daemon=True
    )
    screen_capture_thread.start()
    
    # Thread for Data Cleanup (Data Manager)
    data_cleanup_thread = threading.Thread(
        target=data_manager.start_cleanup_loop, 
        args=(stop_event,), 
        daemon=True
    )
    data_cleanup_thread.start()

    # --- 3. Start the main UI (which starts the audio listener) ---
    # This runs on the main thread
    # We pass the stop_event so the UI can trigger a global shutdown
    try:
        ui_app.start_ui_app(stop_event)
    except KeyboardInterrupt:
        print("Shutdown requested by user.")
        stop_event.set()

    print(f"{config.APP_NAME} has shut down.")

if __name__ == "__main__":
    main()