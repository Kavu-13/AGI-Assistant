import tkinter as tk
import threading
import queue

from ui.main_window import AppWindow
from src import observer

def start_ui_app(stop_event):
    """
    Initializes and runs the main Tkinter application.
    """
    # Queue for communication between interpreter -> UI
    ui_queue = queue.Queue()
    
    # Start the audio listener in a separate thread
    # It needs the UI queue to send data back
    listener_thread = threading.Thread(
        target=observer.start_audio_listener, 
        args=(ui_queue, stop_event), 
        daemon=True
    )
    listener_thread.start()
    
    # Start the Tkinter app
    root = tk.Tk()
    app = AppWindow(root, ui_queue)
    
    # This function will be called when the window is closed
    def on_closing():
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            print("Shutting down...")
            stop_event.set() # Signal all threads to stop
            root.destroy()
            
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()