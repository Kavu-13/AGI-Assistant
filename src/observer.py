import mss
import mss.tools
from PIL import Image
import time
import sounddevice as sd
import soundfile as sf
from pynput import keyboard
import os
import numpy as np 

import config
from src import interpreter 

is_recording = False
audio_data = []
ui_queue = None 

def start_screen_capture(stop_event):
    print("Starting screen capture...")
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        while not stop_event.is_set():
            try:
                sct_img = sct.grab(monitor)
                img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                
                timestamp = int(time.time())
                filename = f"{config.SCREENSHOT_FOLDER}/scr_{timestamp}.png"
                img.save(filename)
                
            except mss.exception.ScreenShotError:
                print("Error: ScreenShotError, skipping a frame.")
            
            time.sleep(config.SCREENSHOT_INTERVAL)
    print("Screen capture stopped.")

def audio_callback(indata, frames, time, status):
    if is_recording:
        audio_data.append(indata.copy())

def on_press(key):
    global is_recording, audio_data
    if key == keyboard.Key.ctrl_l and not is_recording:
        is_recording = True
        audio_data = []
        print("Recording started...")

def on_release(key):
    global is_recording
    if key == keyboard.Key.ctrl_l and is_recording:
        is_recording = False
        print("Recording stopped. Saving file...")
        
        if audio_data:
            os.makedirs(config.AUDIO_FOLDER, exist_ok=True)
            try:
                recording = np.concatenate(audio_data, axis=0)
                
                # Save as 16-bit PCM (WAV)
                sf.write(config.AUDIO_TEMP_FILE, 
                         recording, 
                         config.AUDIO_SAMPLE_RATE, 
                         subtype='PCM_16') # <-- Force 16-bit
                print(f"Audio saved to {config.AUDIO_TEMP_FILE}")

            except Exception as e:
                print(f"CRITICAL: Failed to save audio file: {e}")
                return 

            if ui_queue:
                print("Triggering interpreter...")
                interpreter.handle_new_task(config.AUDIO_TEMP_FILE, ui_queue)
            else:
                print("Error: UI Queue not set. Cannot process task.")

def start_audio_listener(queue_from_ui, stop_event):
    global ui_queue
    ui_queue = queue_from_ui
    print(f"UI Queue set in observer: {ui_queue}")
    
    print("Starting audio listener... Press and hold 'Left Ctrl' to speak.")
    
    key_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
    key_listener.start()
    
    try:
        # Request audio in the format from config (2-channel, 48000Hz, 16-bit)
        with sd.InputStream(
            samplerate=config.AUDIO_SAMPLE_RATE, 
            channels=config.AUDIO_CHANNELS, # <-- This is now 2
            dtype='int16',                 # <-- FORCE 16-bit recording
            callback=audio_callback
        ):
            stop_event.wait()
            
    except Exception as e:
        print(f"CRITICAL: Audio device error: {e}")
    
    key_listener.stop()
    print("Audio listener stopped.")