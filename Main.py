from Frontend.GUI import (
    GraphicalUserInterface,
    SetAssistantStatus,
    ShowTextToScreen,
    TempDirectoryPath,
    SetMicrophoneStatus,
    AnswerModified,
    QueryModifier,
    GetMicrophoneStatus,
    GetAssistantStatus
)

from Backend.Model import FirstLayerDMM
from  Backend.RealtimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from Backend.TextToSpeech import TextToSpeech
from dotenv import dotenv_values
import os
from asyncio import run
from time import sleep
import subprocess
import threading
import json


env_vars = dotenv_values(".env")
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
DefaultMessage = f''' {Username} : Hello {Assistantname} How are you?
{Assistantname}: Welcome {Username}. I am doing well . What's about you?'''

subprocess_list = []
Functions = ["open" , "close" , "play" , "system" , "content" , "google search" , "youtube search"]

def ShowDefaultChatsIfNoChats():
    File = open(r'Data\Chatlog.json' , "r" , encoding='utf-8')
    if len(File.read())<5:
        with open(TempDirectoryPath('Database.data') , 'w' , encoding='utf-8') as file:
            file.write(" ")
        with open(TempDirectoryPath('Responses.data') , 'w' , encoding='utf-8') as file:
            file.write("DefaultMessage")

def ReadChatLogJson():
    with open(r'Data\Chatlog.json' , 'r' , encoding='utf-8') as file:
        chatlog_data = json.load(file)
    return chatlog_data


def ChatLogIntegration():
    json_data = ReadChatLogJson()
    formatted_chatlog = " "
    for entry in json_data:
        if entry["role"] == "user":
         formatted_chatlog += f"{Username} : {entry['content']}\n"
        elif entry["role"] == "assistant":
         formatted_chatlog += f"{Assistantname} : {entry['content']}\n"

        
    formatted_chatlog = formatted_chatlog.replace("User" ,  Username + " ")
    formatted_chatlog = formatted_chatlog.replace("Assistant" , Assistantname + " ")

    with open(TempDirectoryPath('Database.data') , 'w'  , encoding='utf-8') as file:
        file.write(AnswerModified(formatted_chatlog))

def ShowChatsOnGUI():
    File = open(TempDirectoryPath('Database.data') , 'r' , encoding='utf-8')
    Data = File.read()
    if len(str(Data))>0:
        lines = Data.split('\n')
        result = '\n'.join(lines)
        File.close()
        File = open(TempDirectoryPath('Responses.data') , "w" , encoding='utf-8')
        File.write(result)
        File.close()

def InitialExecution():
    SetMicrophoneStatus("True")
    ShowTextToScreen("")
    ShowDefaultChatsIfNoChats()
    ChatLogIntegration()
    ShowChatsOnGUI()

InitialExecution() 

def MainExecution():
    TaskExecution = False
    ImageExecution = False
    ImageGenerationQuery = ""
    Answer = ""

    try:
        SetAssistantStatus("Listening...")
        Query = SpeechRecognition()

        if not Query or Query.strip() == "":
            print("[Warning] No query captured.")
            SetMicrophoneStatus("True")
            SetAssistantStatus("Available...")
            return

        print(f"Captured Query: {Query}")
        ShowTextToScreen(f"{Username} : {Query}")
        SetAssistantStatus("Thinking....")
        Decision = FirstLayerDMM(Query)
        print(f"[DEBUG] Decision from DMM: {Decision}")

        G = any([i for i in Decision if i.startswith("general")])
        R = any([i for i in Decision if i.startswith("realtime")])

        Mearged_query = " and ".join(
            [" ".join(i.split()[1:]) for i in Decision if i.startswith("general") or i.startswith("realtime")]
        )

        # Image generation check
        for queries in Decision:
            if "generate" in queries:
                ImageGenerationQuery = str(queries)
                ImageExecution = True

        # Automation execution check
        for queries in Decision:
            if not TaskExecution:
                if any(queries.startswith(func) for func in Functions):
                    try:
                        Automation(list(Decision))
                        TaskExecution = True
                    except Exception as e:
                        print(f"[Automation Error] {e}")

        # Image generation execution
        if ImageExecution:
            with open(r"Frontend\Files\ImageGeneration.data", "w") as file:
                file.write(f"{ImageGenerationQuery} , True")

            try:
                p1 = subprocess.Popen(
                    ['python', r'Backend\ImageGeneration.py'],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    stdin=subprocess.PIPE, shell=False
                )
                subprocess_list.append(p1)
            except Exception as e:
                print(f"[Error] Starting ImageGeneration: {e}")

        responded = False

        # ✅ Realtime priority check
        if R or ("real time" in Query.lower() or "latest" in Query.lower() or "today" in Query.lower() or "news" in Query.lower() or "current" in Query.lower()):
            SetAssistantStatus("Searching....")
            try:
                query_to_use = Mearged_query if Mearged_query else Query
                Answer = RealtimeSearchEngine(QueryModifier(query_to_use))
                responded = True
            except Exception as e:
                print(f"[Realtime Error] {e}")

        # ✅ General queries
        if not responded:
            for Queries in Decision:
                if "general" in Queries:
                    SetAssistantStatus("Thinking...")
                    QueryFinal = Queries.replace(" general", " ")
                    Answer = ChatBot(QueryModifier(QueryFinal))
                    responded = True
                    break

                elif "realtime" in Queries:
                    SetAssistantStatus("Searching...")
                    QueryFinal = Queries.replace(" realtime", " ")
                    Answer = RealtimeSearchEngine(QueryModifier(QueryFinal))
                    responded = True
                    break

                elif "exit" in Queries:
                    Answer = "Okay, Bye!"
                    responded = True
                    ShowTextToScreen(f"{Assistantname} : {Answer}")
                    SetAssistantStatus("Answering...")
                    TextToSpeech(Answer)
                    os._exit(1)

        # ✅ Fallback safety net
        if not responded:
            print("[Fallback Triggered] Going to ChatBot.")
            Answer = ChatBot(QueryModifier(Query))
            responded = True

        # ✅ Final response output
        if responded and Answer.strip() != "":
            messages = ReadChatLogJson()
            messages.append({"role": "assistant", "content": Answer})
            with open(r'Data\Chatlog.json', 'w', encoding='utf-8') as file:
                json.dump(messages, file, indent=4)

            ShowTextToScreen(f"{Assistantname} : {Answer}")
            SetAssistantStatus("Answering...")
            TextToSpeech(Answer)

    except Exception as err:
        print(f"[Exception in MainExecution] {err}")

    finally:
        SetMicrophoneStatus("True")
        SetAssistantStatus("Available...")
        return True






def FirstThread():
    while True:
        CurrentStatus = GetMicrophoneStatus()

        if CurrentStatus.strip() == "True":  # ✅ Fixed Comparison
            MainExecution()
        
        else:
            AIStatus = GetAssistantStatus()

            if "Available..." in AIStatus:
                sleep(0.1)

            else:
                SetAssistantStatus("Available...")




def SecondThread():

    GraphicalUserInterface()

if __name__ == "__main__":
    thread2 = threading.Thread(target=FirstThread , daemon= True)
    thread2.start()
    SecondThread()



         