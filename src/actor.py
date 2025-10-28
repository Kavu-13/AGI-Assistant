import pyautogui
import time
import json
import os

import config


def execute_automation(plan_json: dict):
    """
    Reads a JSON action plan and uses PyAutoGUI to execute it.
    This version is smarter and can handle three formats:
    1. A full plan: { "action_plan": [ ... ] }
    2. A full plan: { "actions": [ ... ] }
    3. A single action: { "command": "type", ... }
    """
    if not plan_json:
        print("Actor received no action plan.")
        return
        
    actions = plan_json.get("action_plan")  # Try to get "action_plan"
    if not actions:
        actions = plan_json.get("actions")  # If that fails, try "actions"


    # --- Fallback for single action JSON ---
    if not actions:
        # If both are missing, check if the entire response is a single action.
        if "command" in plan_json:
            print("Actor: No 'action_plan' or 'actions' list. Treating as single action.")
            actions = [plan_json] # Wrap the single action in a list
        else:
            # If no 'action_plan' and it's not a single action, then it's an error.
            print("Actor: No 'action_plan' or 'actions' list found and not a valid single action JSON.")
            return
    # --- End of Fallback ---
            
    print(f"--- Executing Automation: {plan_json.get('observed_action', '...')} ---")
    
    for i, action in enumerate(actions):
        command = action.get("command")
        
        # Error checking
        if not command:
            print(f"Error: Skipping malformed action #{i+1}. Missing 'command' key in: {action}")
            continue
            
        time.sleep(config.AUTOMATION_DELAY) # Pause between steps
        
        try:
            if command == "click":
                target_image_name = action.get("target_image")
                if not target_image_name:
                    print(f"Error: Action #{i+1} 'click' is missing 'target_image'.")
                    continue
                    
                target_image_path = os.path.join(config.ASSETS_FOLDER, target_image_name)
                
                if not os.path.exists(target_image_path):
                    print(f"Error: Image not found at {target_image_path}")
                    continue
                
                button_location = pyautogui.locateCenterOnScreen(
                    target_image_path, 
                    confidence=config.PYAUTOGUI_CONFIDENCE
                )
                
                if button_location:
                    pyautogui.click(button_location)
                    print(f"Clicked on {target_image_name}")
                else:
                    print(f"Error: Could not find {target_image_name} on screen.")
            
            elif command == "type":
                text_to_type = action.get("text")
                if text_to_type is None: # Check for None, as "" is valid
                    print(f"Error: Action #{i+1} 'type' is missing 'text'.")
                    continue
                    
                pyautogui.typewrite(text_to_type, interval=0.05)
                print(f"Typed: {text_to_type}")
                
            elif command == "press":
                key_to_press = action.get("key")
                if not key_to_press:
                    print(f"Error: Action #{i+1} 'press' is missing 'key'.")
                    continue
                
                if '+' in key_to_press:
                    keys = key_to_press.split('+')
                    pyautogui.hotkey(*keys)
                else:
                    pyautogui.press(key_to_press)
                
                print(f"Pressed: {key_to_press}")
            
            else:
                print(f"Error: Skipping unknown command '{command}' in action #{i+1}.")
        
        except Exception as e:
            print(f"CRITICAL Error executing action #{i+1} ({action}): {e}")
            
    print("--- Automation Finished ---")