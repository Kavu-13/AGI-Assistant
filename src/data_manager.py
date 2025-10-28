import os
import glob
import time

import config

def cleanup_old_files():
    """
    Deletes files from temp data folders that are older than MAX_DATA_AGE_SECONDS.
    """
    print("Running data cleanup...")
    now = time.time()
    folders_to_clean = [config.SCREENSHOT_FOLDER, config.AUDIO_FOLDER]
    files_deleted = 0
    
    for folder in folders_to_clean:
        if not os.path.exists(folder):
            continue
            
        # Use glob to find all files (use '*' for audio, '*.png' for screenshots)
        pattern = os.path.join(folder, '*.png' if 'screenshots' in folder else '*')
        
        for file_path in glob.glob(pattern):
            try:
                if os.path.isfile(file_path):
                    file_age = now - os.path.getmtime(file_path)
                    
                    if file_age > config.MAX_DATA_AGE_SECONDS:
                        os.remove(file_path)
                        files_deleted += 1
                        # print(f"Deleted old file: {file_path}")
            except Exception as e:
                print(f"Error deleting file {file_path}: {e}")
                
    if files_deleted > 0:
        print(f"Data cleanup complete. Deleted {files_deleted} old files.")

def start_cleanup_loop(stop_event):
    """
    Runs in a background thread, periodically cleaning up old data.
    """
    while not stop_event.is_set():
        cleanup_old_files()
        # Wait for the next cleanup interval, but check stop_event frequently
        for _ in range(config.CLEANUP_INTERVAL_SECONDS):
            if stop_event.is_set():
                break
            time.sleep(1)
    print("Data manager stopped.")