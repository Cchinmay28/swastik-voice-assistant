import speech_recognition as sr
import webbrowser
import pyttsx3
from gtts import gTTS
import pygame
import os
import tkinter as tk
import pyautogui
import warnings
import time
import os
import subprocess
import time
import shutil
import pyautogui
import speech_recognition as sr
import tkinter as tk


warnings.filterwarnings("ignore", category=UserWarning, module="pygame")

phonebook = {
    "kavya": "8128651365",
    "krish": "7779066051",
    "drashti" : "7984909938",
    "ansh"  : "83475927589",

}   

# -----------------------
# Utils
# -----------------------
def is_adb_available():
    return shutil.which("adb") is not None

def call_via_adb(number, timeout=4):
    """
    Uses ADB to start a CALL intent on a connected Android device.
    Returns True if the adb command seems to run without immediate error.
    """
    try:
        cmd = ["adb", "shell", "am", "start", "-a", "android.intent.action.CALL", "-d", f"tel:{number}"]
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, text=True)
        if proc.returncode == 0:
            print("ADB command sent. Your phone should start dialing.")
            return True
        else:
            print("ADB failed:", proc.stderr.strip() or proc.stdout.strip())
            return False
    except Exception as e:
        print("ADB error:", e)
        return False

def open_phone_link_and_type(number, wait=2):
    """
    Fallback: open Phone Link and attempt to type the number and press Enter.
    Works only when Phone Link accepts keyboard input and is focused.
    """
    try:
        # Try opening Phone Link / dialer UI
        print("Opening Phone Link (fallback). Please ensure the Phone Link window is visible.")
        subprocess.run(["start", "ms-phone:"], shell=True)  # opens Phone Link
    except Exception as e:
        print("Could not open Phone Link via URI:", e)

    # Wait for the app to open
    time.sleep(wait)

    # Give you a second to manually focus Phone Link if needed
    print("Will type the number in 2 seconds. Make sure Phone Link window is focused.")
    time.sleep(2)

    try:
        # Type number and try to press Enter to place call
        pyautogui.typewrite(number, interval=0.12)
        pyautogui.press("enter")
        print("Typed number and pressed Enter (fallback).")
        return True
    except Exception as e:
        print("pyautogui error:", e)
        return False

# -----------------------
# GUI popup showing calling status
# -----------------------
def show_call_popup(name, number, duration=4):
    root = tk.Tk()
    root.title("Calling")
    label = tk.Label(root, text=f"Calling {name.capitalize()}: {number}", font=("Arial", 14), padx=20, pady=20)
    label.pack()
    # auto-close after 'duration' seconds
    root.after(int(duration * 1000), root.destroy)
    root.mainloop()

# -----------------------
# Main call flow
# -----------------------
def call_contact_by_name(name):
    key = name.lower().strip()
    if key not in phonebook:
        print("Contact not found:", name)
        return

    number = phonebook[key]
    print(f"Preparing to call {name.capitalize()}: {number}")
    show_call_popup(name, number, duration=1)

    # Try ADB first (real phone call)
    if is_adb_available():
        print("ADB available — attempting to call via connected Android device...")
        ok = call_via_adb(number)
        if ok:
            return
        else:
            print("ADB attempt failed — falling back to Phone Link + automation.")

    # If no ADB or ADB failed, fallback
    success = open_phone_link_and_type(number)
    if not success:
        print("Fallback automation failed. You may need to dial manually in the Phone Link app.")
    else:
        print("Fallback attempt finished — check Phone Link window.")

# -----------------------
# Voice recognition
# -----------------------
def listen_for_contact():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    print("Say the name you want to call... (listening)")

    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.8)
        audio = recognizer.listen(source, phrase_time_limit=4)

    try:
        name = recognizer.recognize_google(audio)
        print("Heard:", name)
        call_contact_by_name(name)
    except sr.UnknownValueError:
        print("Could not understand audio")
    except sr.RequestError as e:
        print("Speech recognition failed:", e)


 
recognizer = sr.Recognizer()
engine = pyttsx3.init() 

def speak(text):
    tts = gTTS(text)
    tts.save('temp.mp3') 
    
    pygame.mixer.init()      # Initialize Pygame mixer

    pygame.mixer.music.load('temp.mp3')    # Load the MP3 file

    pygame.mixer.music.play()    # Play the MP3 file
    
    while pygame.mixer.music.get_busy():     # Keep the program running until the music stops playing
        pygame.time.Clock().tick(10)
    
    pygame.mixer.music.unload()
    os.remove("temp.mp3") 


def processCommand(c):
    if "open" in c :
        result = c.replace("open", "").strip()
        if result.lower():
            speak(f"opening {result}")
            webbrowser.open(f"https://{result}.com")
    
    elif "search" in c.lower():
        speak("what to search for?")
        with sr.Microphone() as source:
                audio = r.listen(source,timeout=2)
                text = r.recognize_google(audio)
        webbrowser.open(f"https://www.google.com/search?q={text}")
    
    elif "close the tab" in c.lower():
        speak("Closing current tab")
        pyautogui.hotkey("ctrl", "w")
    
    elif "power off" in c.lower():
        speak("Goodbye!")
        os.system("shutdown /s /t 1")   # /s = shutdown, /t 1 = after 1 second
    # elif "Take screenshot" in c.lower():
    #     screenshot = pyautogui.screenshot()
    #     screenshot.save("screen.png")
    elif "call" in c :
        callername = c.replace("call", "").strip()
        if callername.lower():
            speak(f"calling {callername}")
            call_contact_by_name(callername)
            pyautogui.hotkey('shift', 'c')
            pyautogui.press("backspace")
            pyautogui.press("enter")
            pyautogui.press("enter")
            
     
if __name__ == "__main__":
    speak("Initializing swastik....")
    speak("how can i help you ?")
    
    while True:
        # Listen for the wake word "swastik"
        # obtain audio from the microphone
        r = sr.Recognizer()
         
        print("recognizing...")
        try:
            with sr.Microphone() as source:
                print("Listening...")
                audio = r.listen(source)
            word = r.recognize_google(audio)
            
            if(word.lower() == "swastik"):
                speak("Ya")
                # Listen for command
                with sr.Microphone() as source:
                    print("swastik Active...")
                    audio = r.listen(source,timeout=2,phrase_time_limit=2)
                    command = r.recognize_google(audio)
                    processCommand(command)

        except Exception as e:
            print("Error; {0}".format(e))


