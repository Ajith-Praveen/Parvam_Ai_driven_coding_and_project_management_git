# MAX PRO Gemini Chatbot - AUTO MODEL DETECT VERSION
# Python 3.14 Compatible

# Install:
# pip install customtkinter google-generativeai SpeechRecognition pyttsx3 pyaudio

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import google.generativeai as genai
import speech_recognition as sr
import pyttsx3
import threading
import json
import os
import time

CONFIG_FILE = "settings.json"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class GeminiBot(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("⚡ MAX PRO Gemini Chatbot")
        self.geometry("1200x780")

        self.api_key = ""
        self.model = None
        self.model_name = "Not Connected"

        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 180)

        self.load_settings()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.build_sidebar()

        self.main = ctk.CTkFrame(self)
        self.main.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        self.chat_ui()

    # ---------------------------------------------------
    # SETTINGS
    # ---------------------------------------------------
    def load_settings(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    self.api_key = data.get("api_key", "")
            except:
                self.api_key = ""

    def save_settings(self):
        with open(CONFIG_FILE, "w") as f:
            json.dump({"api_key": self.api_key}, f)

    # ---------------------------------------------------
    # AUTO MODEL DETECT
    # ---------------------------------------------------
    def init_ai(self):
        try:
            genai.configure(api_key=self.api_key)

            available_models = []

            for model in genai.list_models():
                try:
                    if "generateContent" in model.supported_generation_methods:
                        available_models.append(model.name)
                except:
                    pass

            if not available_models:
                return False

            # Prefer flash models first
            best_model = None

            for m in available_models:
                low = m.lower()
                if "flash" in low:
                    best_model = m
                    break

            if not best_model:
                best_model = available_models[0]

            self.model = genai.GenerativeModel(best_model)
            self.model_name = best_model

            return True

        except Exception as e:
            print(e)
            return False

    # ---------------------------------------------------
    # SIDEBAR
    # ---------------------------------------------------
    def build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=240)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        ctk.CTkLabel(
            self.sidebar,
            text="⚡ MAX PRO",
            font=("Arial", 28, "bold")
        ).pack(pady=20)

        ctk.CTkButton(
            self.sidebar,
            text="💬 Chat",
            command=self.chat_ui
        ).pack(fill="x", padx=15, pady=8)

        ctk.CTkButton(
            self.sidebar,
            text="⚙ Settings",
            command=self.settings_ui
        ).pack(fill="x", padx=15, pady=8)

        self.voice_var = tk.BooleanVar(value=True)

        ctk.CTkSwitch(
            self.sidebar,
            text="🔊 Voice Reply",
            variable=self.voice_var
        ).pack(pady=10)

        self.status = ctk.CTkLabel(self.sidebar, text="Ready")
        self.status.pack(side="bottom", pady=15)

    # ---------------------------------------------------
    # COMMON
    # ---------------------------------------------------
    def clear_main(self):
        for widget in self.main.winfo_children():
            widget.destroy()

    def set_status(self, txt):
        self.status.configure(text=txt)

    def write(self, who, msg):
        self.chatbox.insert("end", f"{who}: {msg}\n\n")
        self.chatbox.see("end")

    # ---------------------------------------------------
    # SETTINGS UI
    # ---------------------------------------------------
    def settings_ui(self):
        self.clear_main()

        ctk.CTkLabel(
            self.main,
            text="⚙ Settings",
            font=("Arial", 24, "bold")
        ).pack(pady=20)

        ctk.CTkLabel(
            self.main,
            text="Enter Gemini API Key"
        ).pack(pady=5)

        self.key_entry = ctk.CTkEntry(
            self.main,
            width=650,
            show="*"
        )
        self.key_entry.pack(pady=10)
        self.key_entry.insert(0, self.api_key)

        ctk.CTkButton(
            self.main,
            text="💾 Save API Key",
            command=self.save_key
        ).pack(pady=10)

        ctk.CTkButton(
            self.main,
            text="🔍 Test Connection",
            command=self.test_connection
        ).pack(pady=10)

        self.result_lbl = ctk.CTkLabel(
            self.main,
            text=f"Current Model: {self.model_name}"
        )
        self.result_lbl.pack(pady=15)

    def save_key(self):
        self.api_key = self.key_entry.get().strip()
        self.save_settings()
        messagebox.showinfo("Saved", "API Key Saved Successfully")

    def test_connection(self):
        self.api_key = self.key_entry.get().strip()

        if not self.api_key:
            messagebox.showerror("Error", "Enter API key first")
            return

        ok = self.init_ai()

        if ok:
            messagebox.showinfo(
                "Success",
                f"Connected Successfully\nUsing:\n{self.model_name}"
            )
            self.result_lbl.configure(
                text=f"Current Model: {self.model_name}"
            )
        else:
            messagebox.showerror(
                "Error",
                "No models available or quota exceeded."
            )

    # ---------------------------------------------------
    # CHAT UI
    # ---------------------------------------------------
    def chat_ui(self):
        self.clear_main()

        self.chatbox = ctk.CTkTextbox(
            self.main,
            font=("Consolas", 15)
        )
        self.chatbox.pack(fill="both", expand=True, padx=10, pady=10)

        bottom = ctk.CTkFrame(self.main)
        bottom.pack(fill="x", padx=10, pady=5)

        self.entry = ctk.CTkEntry(
            bottom,
            placeholder_text="Type your message..."
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=5, pady=5)

        self.entry.bind("<Return>", lambda e: self.send())

        ctk.CTkButton(
            bottom,
            text="🎤",
            width=50,
            command=self.voice_input
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            bottom,
            text="Send",
            width=90,
            command=self.send
        ).pack(side="left", padx=5)

        self.write("System", "Welcome to MAX PRO Gemini Chatbot 🚀")

        if self.api_key:
            self.init_ai()

    # ---------------------------------------------------
    # CHAT
    # ---------------------------------------------------
    def send(self):
        msg = self.entry.get().strip()

        if not msg:
            return

        if not self.api_key:
            self.write("System", "Please enter API key in Settings.")
            return

        if not self.model:
            ok = self.init_ai()
            if not ok:
                self.write(
                    "System",
                    "No models available or quota exceeded."
                )
                return

        self.entry.delete(0, "end")
        self.write("You", msg)

        threading.Thread(
            target=self.ask_ai,
            args=(msg,),
            daemon=True
        ).start()

    def ask_ai(self, msg):
        try:
            self.set_status("Thinking...")

            response = self.model.generate_content(msg)
            reply = response.text

            self.type_reply(reply)

            if self.voice_var.get():
                self.engine.say(reply)
                self.engine.runAndWait()

            self.set_status("Ready")

        except Exception as e:
            error = str(e)

            if "429" in error:
                self.write(
                    "System",
                    "Quota exceeded. Please try later."
                )
            else:
                self.write("Error", error)

            self.set_status("Error")

    def type_reply(self, msg):
        self.chatbox.insert("end", "Bot: ")

        for ch in msg:
            self.chatbox.insert("end", ch)
            self.chatbox.see("end")
            self.update_idletasks()
            time.sleep(0.008)

        self.chatbox.insert("end", "\n\n")

    # ---------------------------------------------------
    # VOICE INPUT
    # ---------------------------------------------------
    def voice_input(self):
        threading.Thread(
            target=self.listen,
            daemon=True
        ).start()

    def listen(self):
        r = sr.Recognizer()

        try:
            self.set_status("Listening...")

            with sr.Microphone() as source:
                audio = r.listen(source)

            text = r.recognize_google(audio)

            self.entry.delete(0, "end")
            self.entry.insert(0, text)

            self.set_status("Voice Ready")

        except:
            self.write("System", "Microphone Error")
            self.set_status("Mic Error")


# ---------------------------------------------------
# START APP
# ---------------------------------------------------
if __name__ == "__main__":
    app = GeminiBot()
    app.mainloop()