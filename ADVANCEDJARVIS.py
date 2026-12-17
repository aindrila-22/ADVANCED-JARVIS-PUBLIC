
# ==========================================================
#                 J.A.R.V.I.S 2.0
#          ADVANCED PERSONAL AI ASSISTANT
#                 PYTHON 3.13
# ==========================================================

import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import queue
import datetime
import webbrowser
import subprocess
import pyttsx3
import speech_recognition as sr
import pyautogui
import requests
import json
import os
import random
import math
import urllib.parse
import time

# ==========================================================
# CONFIGURATION
# ==========================================================

APP_NAME = "J.A.R.V.I.S"
MEMORY_FILE = "jarvis_memory.json"

API_KEY = os.environ.get("GROQ_API_KEY", "")

AI_MODEL = "openai/gpt-oss-120b"

BG = "#050B18"
PANEL = "#0A192B"
BLUE = "#00D9FF"
LIGHT_BLUE = "#8CEBFF"
GREEN = "#00FFAA"
WHITE = "#EAF8FF"
GREY = "#6D91AA"

# ==========================================================
# INITIALIZATION
# ==========================================================

root = tk.Tk()

root.title("J.A.R.V.I.S 2.0 - Advanced AI")
root.geometry("1150x760")
root.minsize(900, 650)
root.configure(bg=BG)

events = queue.Queue()

recognizer = sr.Recognizer()

engine = pyttsx3.init()

# Select a female voice if one is installed
voices = engine.getProperty("voices")

female_voice = None

for voice in voices:
    voice_name = voice.name.lower()

    if any(name in voice_name for name in [
        "zira", "hazel", "susan", "heera",
        "female", "aria", "jenny"
    ]):
        female_voice = voice
        break

if female_voice:
    engine.setProperty("voice", female_voice.id)

engine.setProperty("rate", 165)
engine.setProperty("volume", 1.0)

def speak(text):
    if text:
        engine.say(str(text))
        engine.runAndWait()


tts_lock = threading.Lock()

listening = False
running = True

animation_angle = 0
pulse = 0

# ==========================================================
# MEMORY SYSTEM
# ==========================================================

def load_memory():

    default = {
        "name": "User",
        "history": []
    }

    if os.path.exists(MEMORY_FILE):

        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            default.update(data)
            return default

        except Exception:
            pass

    return default


memory = load_memory()


def save_memory():

    try:

        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(memory, f, indent=4)

    except Exception as e:
        print("Memory error:", e)


# ==========================================================
# VOICE ENGINE
# ==========================================================

def speak(text):

    if not running:
        return

    try:

        events.put(("status", "SPEAKING"))

        with tts_lock:

            if not running:
                return

            engine.say(text)
            engine.runAndWait()

    except Exception as e:
        print("Voice error:", e)

    finally:
        events.put(("status", "ONLINE"))


def speak_async(text):

    threading.Thread(
        target=speak,
        args=(text,),
        daemon=True
    ).start()


# ==========================================================
# AI INTELLIGENCE
# ==========================================================

def ask_ai(question):

    if not API_KEY:

        return (
            "My AI intelligence is not connected yet. "
            "You can still use all my basic commands. "
            "Configure an OpenAI API key to enable "
            "intelligent conversations."
        )

    try:

        url = "https://api.groq.com/openai/v1/chat/completions"

        headers = {
            "Authorization": "Bearer " + API_KEY,
            "Content-Type": "application/json"
        }

        messages = [
            {
                "role": "system",
                "content": (
                    "You are JARVIS, a sophisticated, "
                    "polite and intelligent personal AI "
                    "desktop assistant. You speak clearly, "
                    "helpfully and naturally. Keep answers "
                    "reasonably concise unless asked for detail. "
                    "You cannot physically perform actions "
                    "unless a connected tool is available."
                )
            }
        ]

        for item in memory["history"][-12:]:

            messages.append(item)

        messages.append({
            "role": "user",
            "content": question
        })

        payload = {
            "model": AI_MODEL,
            "messages": messages,
            "temperature": 0.7
        }

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=45
        )

        response.raise_for_status()

        answer = response.json()["choices"][0][
            "message"
        ]["content"]

        memory["history"].append({
            "role": "user",
            "content": question
        })

        memory["history"].append({
            "role": "assistant",
            "content": answer
        })

        memory["history"] = memory["history"][-20:]

        save_memory()

        speak(answer)

        return answer


    except requests.exceptions.Timeout:

        return "The AI server took too long to respond."

    except requests.exceptions.RequestException as e:

        return "AI connection error: " + str(e)

    except Exception as e:

        return "An unexpected AI error occurred: " + str(e)


# ==========================================================
# CHAT DISPLAY
# ==========================================================

def add_message(sender, message):

    chat.configure(state="normal")

    current_time = datetime.datetime.now().strftime("%H:%M")

    chat.insert(
        tk.END,
        "\n" + sender + "  |  " + current_time + "\n",
        "heading"
    )

    chat.insert(
        tk.END,
        str(message) + "\n",
        "body"
    )

    chat.configure(state="disabled")
    chat.see(tk.END)


# ==========================================================
# COMMAND PROCESSOR
# ==========================================================

def process_command(command):

    command = command.lower().strip()

    if not command or not running:
        return

    events.put(("user", command))

    response = None

    # ------------------------------------------------------
    # GREETINGS
    # ------------------------------------------------------

    if command in ["hello", "hi", "hey", "hello jarvis", "hey jarvis"]:

        hour = datetime.datetime.now().hour

        if hour < 12:
            greeting = "Good morning"

        elif hour < 17:
            greeting = "Good afternoon"

        else:
            greeting = "Good evening"

        response = (
            greeting + ", " + memory["name"] +
            ". All systems are operational."
        )

    # ------------------------------------------------------
    # TIME
    # ------------------------------------------------------

    elif "time" in command:

        current_time = datetime.datetime.now().strftime("%I:%M %p")

        response = "The current time is " + current_time

    # ------------------------------------------------------
    # DATE
    # ------------------------------------------------------

    elif "date" in command:

        today = datetime.datetime.now().strftime("%A, %d %B %Y")

        response = "Today is " + today

    # ------------------------------------------------------
    # OPEN GOOGLE
    # ------------------------------------------------------

    elif "open google" in command:

        webbrowser.open("https://www.google.com")

        response = "Opening Google."

    # ------------------------------------------------------
    # OPEN YOUTUBE
    # ------------------------------------------------------

    elif "open youtube" in command:

        webbrowser.open("https://www.youtube.com")

        response = "Opening YouTube."

    # ------------------------------------------------------
    # OPEN GMAIL
    # ------------------------------------------------------

    elif "open gmail" in command:

        webbrowser.open("https://mail.google.com")

        response = "Opening Gmail."

    # ------------------------------------------------------
    # OPEN CHATGPT
    # ------------------------------------------------------

    elif "open chatgpt" in command:

        webbrowser.open("https://chatgpt.com")

        response = "Opening ChatGPT."

    # ------------------------------------------------------
    # OPEN NOTEPAD
    # ------------------------------------------------------

    elif "open notepad" in command:

        try:

            subprocess.Popen(["notepad.exe"])

            response = "Notepad is ready."

        except Exception as e:

            response = "Could not open Notepad: " + str(e)

    # ------------------------------------------------------
    # OPEN CALCULATOR
    # ------------------------------------------------------

    elif "open calculator" in command:

        try:

            subprocess.Popen(["calc.exe"])

            response = "Calculator is ready."

        except Exception as e:

            response = "Could not open Calculator: " + str(e)

    # ------------------------------------------------------
    # GOOGLE SEARCH
    # ------------------------------------------------------

    elif command.startswith("search for "):

        query = command.replace("search for ", "", 1)

        webbrowser.open(
            "https://www.google.com/search?q=" +
            urllib.parse.quote_plus(query)
        )

        response = "Searching Google for " + query

    # ------------------------------------------------------
    # WIKIPEDIA
    # ------------------------------------------------------

    elif command.startswith("wikipedia "):

        topic = command.replace("wikipedia ", "", 1)

        try:

            result = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "query",
                    "format": "json",
                    "prop": "extracts",
                    "exintro": True,
                    "explaintext": True,
                    "titles": topic
                },
                headers={
                    "User-Agent": "JarvisDesktopAssistant/2.0"
                },
                timeout=15
            )

            result.raise_for_status()

            pages = result.json()["query"]["pages"]

            page = next(iter(pages.values()))

            response = page.get(
                "extract",
                "No information found."
            )

            if not response:
                response = "No information found."

            response = response[:1200]

        except Exception:

            response = "Wikipedia is unavailable right now."

    # ------------------------------------------------------
    # PLAY YOUTUBE VIDEO
    # ------------------------------------------------------

    elif command.startswith("play "):

        song = command.replace("play ", "", 1)

        webbrowser.open(
            "https://www.youtube.com/results?search_query=" +
            urllib.parse.quote_plus(song)
        )

        response = "Showing YouTube results for " + song

    # ------------------------------------------------------
    # SCREENSHOT
    # ------------------------------------------------------

    elif "screenshot" in command:

        try:

            filename = (
                "JARVIS_Screenshot_" +
                datetime.datetime.now().strftime("%Y%m%d_%H%M%S") +
                ".png"
            )

            pyautogui.screenshot().save(filename)

            response = "Screenshot saved as " + filename

        except Exception as e:

            response = "Screenshot failed: " + str(e)

    # ------------------------------------------------------
    # JOKES
    # ------------------------------------------------------

    elif "joke" in command:

        jokes = [
            "Why did the computer get cold? It left its Windows open!",

            "Why do programmers prefer dark mode? "
            "Because light attracts bugs!",

            "Why did the computer go to the doctor? "
            "It had a virus!",

            "There are 10 types of people in the world. "
            "Those who understand binary and those who don't."
        ]

        response = random.choice(jokes)

    # ------------------------------------------------------
    # SYSTEM STATUS
    # ------------------------------------------------------

    elif "system status" in command:

        response = (
            "JARVIS is online. "
            "Voice module operational. "
            "Graphical interface operational. "
            "Memory module operational. "
            "AI engine " +
            ("connected." if API_KEY else "not configured.")
        )

    # ------------------------------------------------------
    # SAVE USER NAME
    # ------------------------------------------------------

    elif command.startswith("my name is "):

        name = command.replace("my name is ", "", 1).strip()

        if name:

            memory["name"] = name.title()

            save_memory()

            response = "Understood. I will call you " + name

        else:

            response = "Please tell me your name."

    # ------------------------------------------------------
    # RECALL USER NAME
    # ------------------------------------------------------

    elif "what is my name" in command:

        response = "Your saved name is " + memory["name"]

    # ------------------------------------------------------
    # CLEAR AI CONVERSATION
    # ------------------------------------------------------

    elif command == "clear conversation":

        memory["history"] = []

        save_memory()

        response = "Conversation history has been cleared."

    # ------------------------------------------------------
    # HELP
    # ------------------------------------------------------

    elif command in ["help", "show commands", "commands"]:

        response = (
            "Available commands include: "
            "open Google, open YouTube, open Gmail, "
            "open ChatGPT, open Notepad, open Calculator, "
            "search for something, Wikipedia a topic, "
            "play a song, take screenshot, tell me a joke, "
            "what is the time, what is the date, "
            "system status and clear conversation."
        )

    # ------------------------------------------------------
    # AI CONVERSATION
    # ------------------------------------------------------

    else:

        response = ask_ai(command)

    events.put(("assistant", response))

    speak_async(response)


# ==========================================================
# SEND TEXT COMMAND
# ==========================================================

def send_text():

    command = input_box.get().strip()

    if not command:
        return

    input_box.delete(0, tk.END)

    threading.Thread(
        target=process_command,
        args=(command,),
        daemon=True
    ).start()


# ==========================================================
# VOICE RECOGNITION
# ==========================================================

def listen_voice():

    global listening

    if listening:
        return

    listening = True

    events.put(("status", "LISTENING"))

    def voice_worker():

        global listening

        try:

            with sr.Microphone() as source:

                recognizer.adjust_for_ambient_noise(
                    source,
                    duration=0.5
                )

                audio = recognizer.listen(
                    source,
                    timeout=7,
                    phrase_time_limit=10
                )

            events.put(("status", "PROCESSING"))

            command = recognizer.recognize_google(
                audio,
                language="en-IN"
            )

            threading.Thread(
                target=process_command,
                args=(command,),
                daemon=True
            ).start()

        except sr.WaitTimeoutError:

            events.put((
                "assistant",
                "I did not hear anything. Please try again."
            ))

        except sr.UnknownValueError:

            events.put((
                "assistant",
                "I could not understand your voice."
            ))

        except sr.RequestError:

            events.put((
                "assistant",
                "Voice recognition requires an internet connection."
            ))

        except Exception as e:

            events.put((
                "assistant",
                "Microphone error: " + str(e)
            ))

        finally:

            listening = False

            events.put(("status", "ONLINE"))

    threading.Thread(
        target=voice_worker,
        daemon=True
    ).start()


# ==========================================================
# ANIMATED REACTOR
# ==========================================================

def animate_reactor():

    global animation_angle, pulse

    reactor.delete("all")

    cx = 150
    cy = 150

    # Outer rings

    for radius in [130, 117, 103, 88, 73, 56]:

        reactor.create_oval(
            cx-radius,
            cy-radius,
            cx+radius,
            cy+radius,
            outline="#07557D",
            width=2
        )

    # Rotating dots

    for i in range(24):

        angle = math.radians(
            animation_angle + i * 15
        )

        radius = 115

        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)

        reactor.create_oval(
            x-3,
            y-3,
            x+3,
            y+3,
            fill=BLUE,
            outline=""
        )

    # Inner reactor

    for i in range(8):

        angle = math.radians(
            animation_angle * -2 + i * 45
        )

        radius = 68

        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)

        reactor.create_oval(
            x-5,
            y-5,
            x+5,
            y+5,
            fill=LIGHT_BLUE,
            outline=""
        )

    # Central core

    core_radius = 40 + math.sin(pulse) * 3

    reactor.create_oval(
        cx-core_radius,
        cy-core_radius,
        cx+core_radius,
        cy+core_radius,
        fill="#063C62",
        outline=BLUE,
        width=3
    )

    reactor.create_text(
        cx,
        cy,
        text="J",
        fill=WHITE,
        font=("Arial", 38, "bold")
    )

    animation_angle += 2
    pulse += 0.12

    reactor.after(35, animate_reactor)


# ==========================================================
# EVENT HANDLER
# ==========================================================

def update_interface():

    if not running:
        return

    while not events.empty():

        try:
            event, value = events.get_nowait()

        except queue.Empty:
            break

        if event == "user":

            add_message("YOU", value)

        elif event == "assistant":

            add_message("JARVIS", value)

        elif event == "status":

            status_label.config(text=value)

            if value == "ONLINE":
                status_label.config(fg=GREEN)

            elif value == "LISTENING":
                status_label.config(fg=BLUE)

            elif value == "SPEAKING":
                status_label.config(fg="#FFD166")

            else:
                status_label.config(fg="#FF9900")

    root.after(100, update_interface)


# ==========================================================
# CLEAR CHAT DISPLAY
# ==========================================================

def clear_chat():

    chat.configure(state="normal")

    chat.delete("1.0", tk.END)

    chat.configure(state="disabled")

    add_message("JARVIS", "Display cleared. Systems remain online.")


# ==========================================================
# CLOSE APPLICATION
# ==========================================================

def close_application():

    global running

    if not messagebox.askyesno(
        "JARVIS",
        "Are you sure you want to close JARVIS?"
    ):
        return

    running = False

    save_memory()

    try:
        engine.stop()
    except Exception:
        pass

    root.destroy()


# ==========================================================
# GUI DESIGN
# ==========================================================

# HEADER

header = tk.Frame(
    root,
    bg=PANEL,
    height=85
)

header.pack(fill="x")

header.pack_propagate(False)

tk.Label(
    header,
    text="J.A.R.V.I.S",
    font=("Arial", 28, "bold"),
    fg=BLUE,
    bg=PANEL
).pack(side="left", padx=25, pady=15)

tk.Label(
    header,
    text="ADVANCED ARTIFICIAL INTELLIGENCE",
    font=("Arial", 9),
    fg=LIGHT_BLUE,
    bg=PANEL
).pack(side="left", padx=5, pady=22)

status_label = tk.Label(
    header,
    text="ONLINE",
    font=("Arial", 12, "bold"),
    fg=GREEN,
    bg=PANEL
)

status_label.pack(side="right", padx=30)


# MAIN FRAME

main = tk.Frame(
    root,
    bg=BG
)

main.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=15
)


# LEFT PANEL

left = tk.Frame(
    main,
    bg=BG,
    width=320
)

left.pack(
    side="left",
    fill="y",
    padx=10
)

left.pack_propagate(False)


# REACTOR

reactor = tk.Canvas(
    left,
    width=300,
    height=300,
    bg=BG,
    highlightthickness=0
)

reactor.pack(pady=15)

animate_reactor()


# CORE STATUS

tk.Label(
    left,
    text="SYSTEM INFORMATION",
    font=("Arial", 13, "bold"),
    fg=BLUE,
    bg=BG
).pack(pady=10)

system_information = [
    "CORE SYSTEM       : ONLINE",
    "VOICE MODULE      : READY",
    "MEMORY MODULE     : ACTIVE",
    "GRAPHICAL ENGINE  : ACTIVE",
    "AI ENGINE         : " +
    ("CONNECTED" if API_KEY else "NOT CONFIGURED")
]

for item in system_information:

    tk.Label(
        left,
        text=item,
        font=("Consolas", 10),
        fg=LIGHT_BLUE,
        bg=BG
    ).pack(anchor="w", padx=12, pady=5)


# RIGHT PANEL

right = tk.Frame(
    main,
    bg=PANEL
)

right.pack(
    side="right",
    fill="both",
    expand=True,
    padx=10
)


# COMMAND CENTER

tk.Label(
    right,
    text="COMMAND CENTER",
    font=("Arial", 16, "bold"),
    fg=BLUE,
    bg=PANEL
).pack(pady=15)


# CHAT WINDOW

chat = scrolledtext.ScrolledText(
    right,
    bg="#06101E",
    fg=WHITE,
    font=("Consolas", 11),
    insertbackground=WHITE,
    wrap=tk.WORD,
    borderwidth=0,
    padx=12,
    pady=12
)


chat.tag_config(
    "heading",
    foreground=BLUE,
    font=("Arial", 10, "bold")
)

chat.tag_config(
    "body",
    foreground=WHITE,
    font=("Consolas", 11)
)

chat.configure(state="disabled")


# TEXT INPUT

input_frame = tk.Frame(
    right,
    bg=PANEL
)

input_frame.pack(
    side="bottom",
    fill="x",
    padx=15,
    pady=10
)

input_box = tk.Entry(
    input_frame,
    bg="#10243A",
    fg=WHITE,
    insertbackground=WHITE,
    font=("Arial", 12),
    relief="flat"
)

input_box.pack(
    side="left",
    fill="x",
    expand=True,
    ipady=12,
    padx=5
)

input_box.bind(
    "<Return>",
    lambda event: send_text()
)


# SEND BUTTON

send_button = tk.Button(
    input_frame,
    text="SEND",
    command=send_text,
    bg="#087FAF",
    fg=WHITE,
    font=("Arial", 10, "bold"),
    relief="flat",
    padx=18,
    pady=10,
    cursor="hand2"
)

send_button.pack(side="right", padx=5)


# VOICE BUTTON

voice_button = tk.Button(
    right,
    text="MICROPHONE  |  ACTIVATE VOICE",
    command=listen_voice,
    bg="#075477",
    fg=WHITE,
    font=("Arial", 12, "bold"),
    relief="flat",
    pady=13,
    cursor="hand2"
)

voice_button.pack(
    side="bottom",
    fill="x",
    padx=20,
    pady=8
)


# BOTTOM BUTTONS

bottom = tk.Frame(
    right,
    bg=PANEL
)

bottom.pack(side="bottom", fill="x", padx=15, pady=8)
chat.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=8
)

tk.Button(
    bottom,
    text="CLEAR DISPLAY",
    command=clear_chat,
    bg="#183047",
    fg=WHITE,
    relief="flat",
    padx=12,
    pady=8
).pack(side="left", padx=5)

tk.Button(
    bottom,
    text="HELP",
    command=lambda: threading.Thread(
        target=process_command,
        args=("help",),
        daemon=True
    ).start(),
    bg="#183047",
    fg=WHITE,
    relief="flat",
    padx=12,
    pady=8
).pack(side="left", padx=5)

tk.Button(
    bottom,
    text="EXIT JARVIS",
    command=close_application,
    bg="#792E3B",
    fg=WHITE,
    relief="flat",
    padx=12,
    pady=8
).pack(side="right", padx=5)


# FOOTER

footer = tk.Label(
    root,
    text="STARK INDUSTRIES  |  JARVIS AI CORE  |  PYTHON EDITION",
    bg=PANEL,
    fg="#1689B8",
    font=("Arial", 9),
    pady=8
)

footer.pack(fill="x")


# ==========================================================
# START APPLICATION
# ==========================================================

add_message(
    "JARVIS",
    "Good day, " + memory["name"] +
    ". I am JARVIS. All primary systems are operational."
)

add_message(
    "JARVIS",
    "You can type a command or activate the microphone."
)

add_message(
    "SYSTEM",
    "AI intelligence: " +
    ("Connected." if API_KEY else "Waiting for API configuration.")
)

update_interface()

root.protocol("WM_DELETE_WINDOW", close_application)

root.mainloop()
