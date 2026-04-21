# ==========================================================
# mood_tracker_whisper_fixed.py
# FULL WORKING TERMINAL MOOD TRACKER
# Uses Whisper (with automatic fallback if FFmpeg missing)
# Shows charts immediately, saves only if asked
#
# Install:
# pip install openai-whisper sounddevice scipy librosa numpy textblob matplotlib pandas speechrecognition
#
# Optional but Recommended:
# Install FFmpeg and add to PATH for Whisper file loading
# ==========================================================

import os
import csv
import traceback
from datetime import datetime

import sounddevice as sd
import scipy.io.wavfile as wavfile
import numpy as np
import whisper
import librosa
from textblob import TextBlob
import matplotlib.pyplot as plt
import pandas as pd
import speech_recognition as sr

# ---------------- CONFIG ----------------
CSV_FILE = "mood_history.csv"
recognizer = sr.Recognizer()

print("🧠 Loading Whisper model...")
model = whisper.load_model("base")   # tiny / base / small


# ==========================================================
# RECORD VOICE
# ==========================================================
def record_voice():
    try:
        fs = 44100
        sec = 8

        print("\n🎙 Recording... Speak now")

        audio = sd.rec(
            int(sec * fs),
            samplerate=fs,
            channels=1,
            dtype="float32"
        )
        sd.wait()

        audio_int16 = np.int16(audio * 32767)
        wavfile.write("voice.wav", fs, audio_int16)

        print("✅ Saved voice.wav")
        return "voice.wav"

    except Exception:
        print("\n❌ RECORD ERROR:")
        traceback.print_exc()
        return None


# ==========================================================
# WHISPER STT (FFmpeg) + FALLBACK
# ==========================================================
def speech_to_text(file):
    try:
        print("\n🧠 Whisper listening...")

        import librosa
        import numpy as np

        # Load WAV manually (NO ffmpeg)
        audio, sr = librosa.load(file, sr=16000, mono=True)

        # Ensure float32 numpy array
        audio = np.array(audio, dtype=np.float32)

        # Directly pass waveform array to Whisper
        result = model.transcribe(
            audio=audio,
            language="en",
            fp16=False
        )

        text = result["text"].strip()
        return text

    except Exception as e:
        print("\n❌ Whisper Error:")
        print(e)
        return ""

# ==========================================================
# VOICE FEATURES
# ==========================================================
def analyze_voice(file):
    y, sr_rate = librosa.load(file, sr=None, mono=True)

    energy = float(np.mean(librosa.feature.rms(y=y)))

    pitches, mags = librosa.piptrack(y=y, sr=sr_rate)
    pitch_vals = pitches[pitches > 0]

    pitch = float(np.mean(pitch_vals)) if len(pitch_vals) else 0.0

    if pitch < 140:
        tone = "Deep / Serious"
    elif pitch < 240:
        tone = "Balanced / Normal"
    else:
        tone = "Sharp / Excited"

    return pitch, energy, tone


# ==========================================================
# MOOD DETECTOR
# ==========================================================
def detect_mood(text):
    t = text.lower()

    moods = {
        "happy": ["happy", "great", "joy", "love", "awesome", "excited"],
        "sad": ["sad", "hurt", "cry", "down", "lonely"],
        "angry": ["angry", "mad", "rage", "hate", "annoyed"],
        "fear": ["fear", "scared", "panic", "afraid", "nervous"],
        "calm": ["calm", "fine", "relaxed", "peaceful"],
        "surprise": ["wow", "shock", "unexpected", "omg"]
    }

    scores = {k: 0 for k in moods}

    for mood, words in moods.items():
        for w in words:
            if w in t:
                scores[mood] += 1

    best = max(scores, key=scores.get)

    if scores[best] == 0:
        pol = TextBlob(text).sentiment.polarity

        if pol > 0.35:
            return "happy"
        elif pol < -0.35:
            return "sad"
        else:
            return "neutral"

    return best


# ==========================================================
# SAVE HISTORY
# ==========================================================
def save_history(timestamp, mood, polarity, tone, pitch, energy, text):
    exists = os.path.exists(CSV_FILE)

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        if not exists:
            writer.writerow([
                "timestamp",
                "mood",
                "polarity",
                "tone",
                "pitch",
                "energy",
                "text"
            ])

        writer.writerow([
            timestamp,
            mood,
            polarity,
            tone,
            pitch,
            energy,
            text
        ])


# ==========================================================
# CHARTS (SHOW NOW, SAVE IF ASKED)
# ==========================================================
def show_charts(save=False):
    if not os.path.exists(CSV_FILE):
        print("No history found.")
        return

    df = pd.read_csv(CSV_FILE)

    if len(df) == 0:
        print("No data.")
        return

    df["timestamp"] = pd.to_datetime(df["timestamp"])

    mood_map = {
        "sad": -2,
        "fear": -1,
        "angry": -1.5,
        "neutral": 0,
        "calm": 1,
        "happy": 2,
        "surprise": 1.5
    }

    df["score"] = df["mood"].map(mood_map).fillna(0)

    # ---------- Mood Swing ----------
    plt.figure(figsize=(12, 5))
    plt.plot(df["timestamp"], df["score"], marker="o", linewidth=2)
    plt.title("Mood Swings Over Time")
    plt.xlabel("Time")
    plt.ylabel("Mood Score")
    plt.grid(True)
    plt.tight_layout()

    if save:
        plt.savefig("mood_swings_chart.png")

    plt.show()

    # ---------- Pitch ----------
    plt.figure(figsize=(12, 5))
    plt.plot(df["timestamp"], df["pitch"], marker="o", linewidth=2)
    plt.title("Voice Pitch Trend")
    plt.xlabel("Time")
    plt.ylabel("Pitch (Hz)")
    plt.grid(True)
    plt.tight_layout()

    if save:
        plt.savefig("pitch_chart.png")

    plt.show()

    # ---------- Mood Count ----------
    plt.figure(figsize=(8, 5))
    df["mood"].value_counts().plot(kind="bar")
    plt.title("Mood Frequency")
    plt.tight_layout()

    if save:
        plt.savefig("mood_distribution.png")

    plt.show()


# ==========================================================
# ANALYZE REPORT
# ==========================================================
def analyze_text(text, tone="N/A", pitch=0, energy=0):
    blob = TextBlob(text)
    polarity = float(blob.sentiment.polarity)

    mood = detect_mood(text)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    save_history(timestamp, mood, polarity, tone, pitch, energy, text)

    print("\n====================================")
    print("MOOD REPORT")
    print("====================================")
    print("Text      :", text)
    print("Mood      :", mood.upper())
    print("Polarity  :", round(polarity, 3))
    print("Tone      :", tone)
    print("Pitch     :", round(pitch, 2))
    print("Energy    :", round(energy, 4))
    print("====================================")

    ask = input("\nSave chart images too? (y/n): ").lower()

    if ask == "y":
        show_charts(save=True)
        print("\n📊 Charts shown + saved")
    else:
        show_charts(save=False)
        print("\n📊 Charts shown only")


# ==========================================================
# MAIN MENU
# ==========================================================
def main():
    while True:
        print("\n========== WHISPER MOOD TRACKER ==========")
        print("1. Analyze Typed Mood")
        print("2. Analyze Voice Mood")
        print("3. Show Charts")
        print("4. Exit")

        ch = input("\nChoice: ")

        if ch == "1":
            text = input("\nEnter text:\n> ")
            analyze_text(text)

        elif ch == "2":
            file = record_voice()

            if file:
                text = speech_to_text(file)

                if text:
                    pitch, energy, tone = analyze_voice(file)
                    analyze_text(text, tone, pitch, energy)
                else:
                    print("No speech recognized.")

        elif ch == "3":
            ask = input("Save charts too? (y/n): ").lower()
            show_charts(save=(ask == "y"))

        elif ch == "4":
            break

        else:
            print("Invalid option")


# ==========================================================
# START
# ==========================================================
if __name__ == "__main__":
    main()