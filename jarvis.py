import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import requests
from openai import OpenAI
from gtts import gTTS
import pygame
import os



# Configuration

OPENAI_API_KEY = "<Your OpenAI API Key>"
NEWS_API_KEY = "<Your NewsAPI Key>"

client = OpenAI(api_key=OPENAI_API_KEY)

recognizer = sr.Recognizer()
engine = pyttsx3.init()



# Text to speech


def speak_old(text):
    engine.say(text)
    engine.runAndWait()


def speak(text):
    try:
        print("Jarvis:", text)

        tts = gTTS(text=text, lang="en")
        tts.save("temp.mp3")

        pygame.mixer.init()
        pygame.mixer.music.load("temp.mp3")
        pygame.mixer.music.play()

        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

        pygame.mixer.music.unload()
        pygame.mixer.quit()

        if os.path.exists("temp.mp3"):
            os.remove("temp.mp3")

    except Exception as e:
        print("TTS Error:", e)


# Openai


def aiProcess(command):
    try:
        response = client.responses.create(
            model="gpt-5.6-mini",
            instructions=(
                "You are Jarvis, a helpful virtual assistant. "
                "Give short, clear responses."
            ),
            input=command
        )

        return response.output_text

    except Exception as e:
        print("OpenAI Error:", e)
        return "Sorry, I couldn't process that request."


# Command processing


def processCommand(command):

    command = command.lower().strip()

    # Open websites
    if "open google" in command:
        speak("Opening Google.")
        webbrowser.open("https://google.com")

    elif "open facebook" in command:
        speak("Opening Facebook.")
        webbrowser.open("https://facebook.com")

    elif "open youtube" in command:
        speak("Opening YouTube.")
        webbrowser.open("https://youtube.com")

    elif "open linkedin" in command:
        speak("Opening LinkedIn.")
        webbrowser.open("https://linkedin.com")

    # Play music
    elif command.startswith("play"):

        parts = command.split(maxsplit=1)

        if len(parts) < 2:
            speak("Please tell me which song to play.")
            return

        song = parts[1]

        if song in musicLibrary.music:
            speak(f"Playing {song}.")
            webbrowser.open(musicLibrary.music[song])
        else:
            speak(f"I couldn't find {song} in your music library.")

    # News
    elif "news" in command:

        try:
            url = (
                "https://newsapi.org/v2/top-headlines"
                f"?country=in&apiKey={NEWS_API_KEY}"
            )

            response = requests.get(url, timeout=10)

            if response.status_code != 200:
                speak("Sorry, I couldn't get the news.")
                print("NewsAPI error:", response.text)
                return

            data = response.json()
            articles = data.get("articles", [])

            if not articles:
                speak("I couldn't find any news.")
                return

            speak("Here are the latest headlines.")

            for article in articles[:5]:
                title = article.get("title")

                if title:
                    speak(title)

        except requests.RequestException as e:
            print("News request error:", e)
            speak("There was a problem getting the news.")

    # AI
    else:
        output = aiProcess(command)
        speak(output)



# Main program


if __name__ == "__main__":

    speak("Initializing Jarvis.")

    with sr.Microphone() as source:

        print("Calibrating microphone...")
        recognizer.adjust_for_ambient_noise(source, duration=1)

    print("Jarvis is ready.")

    while True:

        try:

            
            #Listen for "Jarvis"

            with sr.Microphone() as source:

                print("\nListening for wake word...")

                audio = recognizer.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=3
                )

            try:
                word = recognizer.recognize_google(audio)
                print("Heard:", word)

            except sr.UnknownValueError:
                continue

            if word.lower().strip() != "jarvis":
                continue

           
            # Wake word detected
           

            speak("Yes?")

           
            # Listen for command

            with sr.Microphone() as source:

                print("Jarvis Active...")
                
                audio = recognizer.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=10
                )

            try:
                command = recognizer.recognize_google(audio)

                print("Command:", command)

                processCommand(command)

            except sr.UnknownValueError:
                speak("Sorry, I didn't understand that.")

            except sr.RequestError as e:
                print("Speech recognition service error:", e)
                speak("The speech recognition service is unavailable.")

        except sr.WaitTimeoutError:
            print("Listening timed out.")

        except KeyboardInterrupt:
            print("\nJarvis shutting down.")
            break

        except Exception as e:
            print("Unexpected error:", e)
