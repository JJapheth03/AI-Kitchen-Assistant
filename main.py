# =============================================================================
# PART 1: IMPORTS AND SETUP
# =============================================================================
import cv2
import numpy as np
import requests
import json
import os
from gtts import gTTS
from googletrans import Translator
from playsound import playsound
import speech_recognition as sr

# --- PASTE YOUR API KEY HERE ---
API_KEY = "YOUR_API_KEY_HERE"

# --- LANGUAGE SETTINGS ---
# We will set these inside the loop
recognition_language = 'en-IN' 
tts_language = 'en'            

# =============================================================================
# PART 2: HELPER FUNCTIONS (The App's "Superpowers")
# =============================================================================

def speak(text_to_speak):
    """Takes text and speaks it out loud using Google Text-to-Speech."""
    global tts_language
    print(f"Speaking: {text_to_speak}")
    try:
        tts = gTTS(text=text_to_speak, lang=tts_language)
        filename = "temp_speech.mp3"
        tts.save(filename)
        playsound(filename)
        os.remove(filename)
    except Exception as e:
        print(f"Error in speak function: {e}")

def get_recipe_details(recipe_id):
    # ... (This function is the same, no changes needed)
    url = f"https://api.spoonacular.com/recipes/{recipe_id}/information?apiKey={API_KEY}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        details = response.json()
        if 'instructions' in details and details['instructions']:
            speak("Here are the instructions.")
            import re
            clean_instructions = re.sub('<[^<]+?>', '', details['instructions'])
            speak(clean_instructions)
        else:
            speak("Sorry, I could not find detailed instructions for that recipe.")
    except Exception as e:
        print(f"Error fetching recipe details: {e}")

def get_recipes(ingredients_list):
    # ... (This function is the same, no changes needed)
    if not ingredients_list:
        speak("I don't see any ingredients to search for.")
        return
    ingredients_str = ",".join(ingredients_list)
    speak(f"Searching for recipes with {ingredients_str}")
    url = f"https://api.spoonacular.com/recipes/findByIngredients?ingredients={ingredients_str}&number=3&apiKey={API_KEY}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        recipes = response.json()
        if not recipes:
            speak("Sorry, I could not find any recipes.")
            return
        speak(f"I found {len(recipes)} recipes.")
        recipe_choices = {}
        for i, recipe in enumerate(recipes):
            recipe_choices[i+1] = {'id': recipe['id'], 'title': recipe['title']}
            speak(f"Option {i+1}: {recipe['title']}")
        speak("Which recipe would you like to hear the instructions for? Please type the number in the command prompt.")
        choice_str = input("Enter the recipe number (e.g., 1): ")
        choice = int(choice_str)
        if choice in recipe_choices:
            get_recipe_details(recipe_choices[choice]['id'])
        else:
            speak("That's not a valid choice.")
    except Exception as e:
        print(f"Error in get_recipes: {e}")

def listen_for_command():
    # ... (This function is the same, no changes needed)
    global recognition_language
    r = sr.Recognizer()
    with sr.Microphone() as source:
        speak("I'm listening...")
        print("Listening for a command...")
        r.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
            print("Recognizing...")
            command = r.recognize_google(audio, language=recognition_language)
            print(f"You said: {command}")
            return command.lower()
        except Exception: # Catches all sr errors
            speak("Sorry, I did not understand that.")
            return ""

# =============================================================================
# PART 3: MAIN PROGRAM
# =============================================================================

# --- LOAD THE YOLO MODEL ---
print("Loading YOLO model... This may take a moment.")
net = cv2.dnn.readNet('model/yolov3.weights', 'model/yolov3.cfg')
classes = []
with open('model/coco.names', 'r') as f:
    classes = f.read().splitlines()
print("Model loaded successfully.")

# --- WEBCAM FEED PROCESSING ---
cap = cv2.VideoCapture(0)
cv2.namedWindow('AI Kitchen Assistant', cv2.WINDOW_NORMAL) 

detected_ingredients = set()

while True:
    _, frame = cap.read()
    if not _: # If frame is not read correctly
        break
    height, width, _ = frame.shape

    blob = cv2.dnn.blobFromImage(frame, 1/255.0, (416, 416), swapRB=True, crop=False)
    net.setInput(blob)
    output_layer_names = net.getUnconnectedOutLayersNames()
    layer_outputs = net.forward(output_layer_names)

    # --- PROCESS DETECTIONS ---
    boxes = []
    confidences = []
    class_ids = []

    for output in layer_outputs:
        for detection in output:
            scores = detection[5:]
            class_id = np.argmax(scores)
            confidence = scores[class_id]
            if confidence > 0.5:
                center_x = int(detection[0] * width)
                center_y = int(detection[1] * height)
                w = int(detection[2] * width)
                h = int(detection[3] * height)
                x = int(center_x - w / 2)
                y = int(center_y - h / 2)
                boxes.append([x, y, w, h])
                confidences.append(float(confidence))
                class_ids.append(class_id)

    indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
    font = cv2.FONT_HERSHEY_PLAIN
    colors = np.random.uniform(0, 255, size=(len(classes), 3))
    
    detected_ingredients.clear() 

    if len(indexes) > 0:
        for i in indexes.flatten():
            label = str(classes[class_ids[i]])
            detected_ingredients.add(label) 
            x, y, w, h = boxes[i]
            confidence = str(round(confidences[i], 2))
            color = colors[class_ids[i]]
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            cv2.putText(frame, label + " " + confidence, (x, y + 20), font, 2, (255, 255, 255), 2)

    cv2.imshow('AI Kitchen Assistant', frame)
    
    # --- CHECK FOR KEY PRESSES ---
    key = cv2.waitKey(1)
    
    if key == ord('q'):
        break
    elif key == ord('s'):
        get_recipes(list(detected_ingredients))
    elif key == ord('t'):
        spoken_command = listen_for_command()
        if spoken_command:
            spoken_ingredients = spoken_command.split()
            get_recipes(spoken_ingredients)
    elif key == ord('1'):
        recognition_language = 'en-IN'
        tts_language = 'en'
        speak("Language set to English.")
    elif key == ord('2'):
        recognition_language = 'hi-IN'
        tts_language = 'hi'
        speak("Language set to Hindi.")
    elif key == ord('3'):
        recognition_language = 'te-IN'
        tts_language = 'te'
        speak("Language set to Telugu.")

# Clean up
cap.release()
cv2.destroyAllWindows()