from AppOpener import close, open as appopen
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from groq import Groq
import webbrowser
import subprocess
import requests
import keyboard
import os
import asyncio

env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")

# initialize groq apikey
client = Groq(api_key=GroqAPIKey)




def GoogleSearch(topic: str):
    search(topic)
    return True

def content(topic: str):
    def OpenNotepad(file):
        subprocess.Popen(["notepad.exe", file])

    def ContentWriterAI(prompt):
        completion = client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=[{"role": "system", "content": "You are a content writer."},
                      {"role": "user", "content": prompt}],
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True
        )
        answer = ""
        for chunk in completion:
            if chunk.choices[0].delta.content:
                answer += chunk.choices[0].delta.content
        return answer.replace("</s>", " ")

    topic = topic.replace("content ", "")
    content_by_ai = ContentWriterAI(topic)

    filename = rf"Data\{topic.lower().replace(' ', '_')}.txt"
    with open(filename, "w", encoding="utf-8") as file:
        file.write(content_by_ai)

    OpenNotepad(filename)
    return True

def YouTubeSearch(topic: str):
    url = f"https://www.youtube.com/results?search_query={topic}"
    webbrowser.open(url)
    return True

def PlayYouTube(query: str):
    playonyt(query)
    return True

def OpenApp(app: str, sess=requests.session()):
    try:
        appopen(app, match_closest=True, output=True, throw_error=True)
        return True
    except:
        def extract_links(html):
            if html is None: return []
            soup = BeautifulSoup(html, 'html.parser')
            links = soup.find_all('a', {'jsname': "UWckNb"})
            return [link.get('href') for link in links]

        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {"user-agent": "Mozilla/5.0"}
            response = sess.get(url, headers=headers)
            return response.text if response.status_code == 200 else None

        html = search_google(app)
        if html:
            link = extract_links(html)[0]
            webopen(link)
        return True

def CloseApp(app: str):
    try:
        close(app, match_closest=True, output=True, throw_error=True)
        return True
    except:
        return False

def system(command: str):
    if command == "mute":
        keyboard.press_and_release("volume mute")
    elif command == "unmute":
        keyboard.press_and_release("volume mute")
    elif command == "volume up":
        keyboard.press_and_release("volume up")
    elif command == "volume down":
        keyboard.press_and_release("volume down")
    return True




def TranslateAndExecute(commands: list[str]):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    funcs = []

    for command in commands:
        command = command.strip().lower()

        if command.startswith("open"):
            funcs.append(loop.run_in_executor(None, OpenApp, command.replace("open ", "", 1)))

        elif command.startswith("close"):
            funcs.append(loop.run_in_executor(None, CloseApp, command.replace("close ", "", 1)))

        elif command.startswith("play"):
            funcs.append(loop.run_in_executor(None, PlayYouTube, command.replace("play ", "", 1)))

        elif command.startswith("content"):
            funcs.append(loop.run_in_executor(None, content, command.replace("content ", "", 1)))

        elif command.startswith("google search"):
            funcs.append(loop.run_in_executor(None, GoogleSearch, command.replace("google search ", "", 1)))

        elif command.startswith("youtube search"):
            funcs.append(loop.run_in_executor(None, YouTubeSearch, command.replace("youtube search ", "", 1)))

        elif command.startswith("system"):
            funcs.append(loop.run_in_executor(None, system, command.replace("system ", "", 1)))

        else:
            print(f"[Automation] No function found for: {command}")

    loop.run_until_complete(asyncio.gather(*funcs, return_exceptions=True))
    loop.close()
    return True


def Automation(commands: list[str]):
    return TranslateAndExecute(commands)
