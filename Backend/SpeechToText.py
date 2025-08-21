from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import dotenv_values
import os
import mtranslate as mt
import time

env_vars = dotenv_values(".env")
InputLanguage = env_vars.get("InputLanguage")


HtmlCode = '''<!DOCTYPE html>
<html lang="en">
<head>
    <title>Speech Recognition</title>
</head>
<body>
    <button id="start" onclick="startRecognition()">Start</button>
    <button id="end" onclick="stopRecognition()">Stop</button>
    <p id="output"></p>
    <script>
        const output = document.getElementById('output');
        let recognition;

        function startRecognition() {
            window.SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            recognition = new SpeechRecognition();
            recognition.lang = '';
            recognition.continuous = false;
            recognition.interimResults = false;

            recognition.onresult = function(event) {
                const transcript = event.results[0][0].transcript.trim();
                output.textContent = transcript;
            };

            recognition.onend = function() {
                // Do not auto-restart here
            };

            recognition.start();
        }

        function stopRecognition() {
            if (recognition) recognition.stop();
        }
    </script>
</body>
</html>'''

# Set language
HtmlCode = HtmlCode.replace("recognition.lang = '';", f"recognition.lang = '{InputLanguage}';")

# Create data directory and save HTML
os.makedirs("Data", exist_ok=True)
with open("Data/Voice.html", "w", encoding="utf-8") as f:
    f.write(HtmlCode)

current_dir = os.getcwd()
Link = f"file:///{current_dir.replace(os.sep, '/')}/Data/Voice.html"

# Setup Chrome options
chrome_options = Options()
chrome_options.add_argument("--use-fake-ui-for-media-stream")
chrome_options.add_argument("--use-fake-device-for-media-stream")
user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko ) Chrome/89.0.142.86 Safari/537.36"
chrome_options.add_argument(f'user-agent={user_agent}')

service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)

TempDirPath = os.path.join(current_dir, "Frontend", "Files")
os.makedirs(TempDirPath, exist_ok=True)

def SetAssistanceStatus(Status):
    with open(os.path.join(TempDirPath, "Status.data"), "w", encoding="utf-8") as f:
        f.write(Status)

def QueryModifier(Query):
    new_query = Query.lower().strip()
    query_words = new_query.split()
    question_words = ["how", "when", "what", "who", "can you", "where", "which", "whose", "whom"]

    if any(word + " " in new_query for word in question_words):
        new_query = new_query.rstrip(".!?") + "?"
    else:
        new_query = new_query.rstrip(".!?") + "."

    return new_query.capitalize()

def UniversalTranslator(Text):
    return mt.translate(Text, "en", "auto").capitalize()

# ✅ FIXED: Speech Recognition logic
def SpeechRecognition():
    driver.get(Link)
    while True:
        try:
            driver.find_element(By.ID, "start").click()
            print("🎤 Listening...")
            time.sleep(7)  # Wait to capture voice input
            Text = driver.find_element(By.ID, "output").text.strip()

            driver.find_element(By.ID, "end").click()
            time.sleep(0.2)  # Allow stop

            if Text:
                print("✅ Captured:", Text)
                if InputLanguage.lower().startswith("en"):
                    return QueryModifier(Text)
                else:
                    SetAssistanceStatus("Translating...")
                    return QueryModifier(UniversalTranslator(Text))
            else:
                print("⚠️ No input detected.")
        except Exception as e:
            print("⛔ Error in recognition:", e)
            time.sleep(1)

# Run continuously
if __name__ == "__main__":
    while True:
        query = SpeechRecognition()
        print("🔁 Query:", query)
