import cv2
import os
import sqlite3
from datetime import datetime
import speech_recognition as sr
import pyttsx3
import face_recognition
import numpy as np

def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()

def listen(prompt=""):
    if prompt:
        speak(prompt)

    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = recognizer.listen(source, timeout=5)
            text = recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text
        except Exception as e:
            print("Could not understand audio:", e)
            speak("Sorry, I didn't catch that.")
            return ""

def register_visitor(frame):
    speak("Hello visitor. Please tell me your name.")
    name = listen()

    if not name:
        name = input("Enter Visitor Name: ")

    speak(f"Welcome {name}, to the office.")

    photo_path = f"visitors/visitor_photos/{name}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg"
    os.makedirs(os.path.dirname(photo_path), exist_ok=True)
    cv2.imwrite(photo_path, frame)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    encodings = face_recognition.face_encodings(rgb)

    if encodings:
        encoding = encodings[0]
        np.save(f"face_dataset/{name}.npy", encoding)
        print(f"Visitor face encoding saved for {name}.")
    else:
        print("No face found to encode.")

    time_in = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect('database/attendance.db')
    cur = conn.cursor()
    try:
        cur.execute('''INSERT INTO visitors (name, contact, reason, visit_to, time_in, photo_path)VALUES (?, ?, ?, ?, ?, ?)''', (name, "", "", "", time_in, photo_path))
        conn.commit()
    except Exception as e:
        print("Error inserting visitor:", e)
    conn.close()

    print("Visitor registered successfully.")
    speak("Your entry has been recorded. Thank you.")
    return name
