import tkinter as tk
from tkinter import scrolledtext, messagebox
import json
from src import actor # To run the automation
import config

class AppWindow(tk.Frame):
    def __init__(self, master, ui_queue):
        super().__init__(master)
        master.title(config.APP_NAME)
        master.geometry("500x400")
        
        self.ui_queue = ui_queue
        self.current_action_plan = None
        
        # --- Widgets ---
        self.title_label = tk.Label(master, text="AGI Assistant", font=("Arial", 16))
        self.title_label.pack(pady=10)
        
        self.status_label = tk.Label(master, text="Status: Listening (Hold Left Ctrl to speak)", font=("Arial", 10), fg="blue")
        self.status_label.pack(pady=5)
        
        self.info_label = tk.Label(master, text="Last Detected Action:", font=("Arial", 12))
        self.info_label.pack(pady=5)
        
        self.action_text = scrolledtext.ScrolledText(master, height=10, width=50, state=tk.DISABLED, wrap=tk.WORD)
        self.action_text.pack(pady=10, padx=10)
        
        self.run_button = tk.Button(master, text="Run Automation", command=self.run_automation, state=tk.DISABLED)
        self.run_button.pack(pady=10)
        
        # Start checking the queue
        self.check_queue()

    def check_queue(self):
        """
        Periodically check the queue for new tasks from the interpreter.
        """
        try:
            while not self.ui_queue.empty():
                self.current_action_plan = self.ui_queue.get_nowait()
                self.display_action_plan(self.current_action_plan)
                
        except Exception:
            pass # Queue is empty
            
        # Reschedule itself
        self.master.after(250, self.check_queue)

    def display_action_plan(self, plan):
        """
Read the plan from the queue and update the UI.
        """
        self.status_label.config(text="Status: New suggestion found!", fg="green")
        
        self.action_text.config(state=tk.NORMAL)
        self.action_text.delete(1.0, tk.END)
        
        pretty_json = json.dumps(plan, indent=2)
        self.action_text.insert(tk.END, pretty_json)
        self.action_text.config(state=tk.DISABLED)
        
        self.run_button.config(state=tk.NORMAL)

    def run_automation(self):
        """
        Called when the 'Run' button is clicked.
        """
        if self.current_action_plan:
            self.status_label.config(text="Status: Executing automation...", fg="orange")
            self.run_button.config(state=tk.DISABLED)
            
            try:
                # Run the actor logic
                actor.execute_automation(self.current_action_plan)
            except Exception as e:
                messagebox.showerror("Automation Error", f"An error occurred: {e}")
            
            self.status_label.config(text="Status: Automation finished. Listening...", fg="blue")
            self.current_action_plan = None
        else:
            messagebox.showwarning("No Action", "No action plan is loaded.")