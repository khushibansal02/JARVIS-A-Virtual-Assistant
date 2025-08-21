from groq import Groq
from json import load , dump
import datetime
from dotenv import dotenv_values

# load env variables from env file
env_vars = dotenv_values(".env")

Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")

# initialize the groq client 
client = Groq(api_key = GroqAPIKey)

messages = []

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which also has real-time up-to-date information from the internet.
*** Do not tell time until I ask, do not talk too much, just answer the question.***
*** Reply in only English, even if the question is in Hindi, reply in English.***
*** Do not provide notes in the output, just answer the question and never mention your training data. ***
"""
# a list of system instruction for the chatbot
SystemChatBot = [
    {"role" : "system" , "content":"System"}
]

# attempt to load a chat log from json file
try:
    with open(r"Data\ChatLog.json", "r") as f:
        # load existing messages from the chat log
        messages = load(f)
except FileNotFoundError:
# if the file is not found create  a json file to store chat logs
    with open(r"Data\Chatlog.json" , "w") as f:
        dump([], f)


def RealtimeInformation():
    current_date_time = datetime.datetime.now()
    # tell day of the week
    day = current_date_time.strftime("%A")
    # tell day of the month
    date = current_date_time.strftime("%d")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%H")
    minute = current_date_time.strftime("%M")
    second = current_date_time.strftime("%S")

# format the time into a string
    data = f"Please use this real time information if needed,\n"
    data += f"Day:{day}\n Date:{date}\n Month:{month}\n"
    data += f"Time:{hour}\n hours:{minute}\n minutes:{second} seconds\n"
    return data

# function to modify the answer of the chatbot formatting
def AnswerModifier(Answer):
    # split the responses into lines
    lines =  Answer.split('\n')
    # remove empty lines or strings
    non_empty_lines = [line for line in lines if line.strip()]
    # join the cleaned line back together
    modified_answer = '\n'.join(non_empty_lines)
    return modified_answer

# main chatbot queries to handle queries
def ChatBot(Query):
    """"This function send user query to chatbot then AI responses it"""
    try:
        with open(r"Data\Chatlog.json", "r") as f:
            messages = load(f)
        messages.append({"role" : "user" , "content" : f"{Query}"})

        completion = client.chat.completions.create(
            # specify ai model to use
            model = "llama3-70b-8192",
            # include system instruction
            messages = SystemChatBot + [{"role" : "system", "content" : "RealtimeInformation()"}] + messages,
            # limit the maximum tokens in response
            max_tokens = 1024,
            # adjust response randomness
            temperature = 0.7,
            # use nucleus sampling to adjust diversity
            top_p = 1,
            stream = True,
            stop = None


        )
# store ai response
        Answer = ""

        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content
            # cleanup unwanted tokens
        Answer = Answer.replace("</s>" , " ")

        messages.append({"role" : "assistant" , "content": Answer})

        # save the updated chat logs
        with open(r"Data\Chatlog.json" , "w") as f:
            dump(messages , f , indent=4)
        return AnswerModifier(Answer=Answer)
    
    except Exception as e:
        print(f"Error:{e}")
        with open(r"Data\Chatlog.json" , "w") as f:
            dump([], f, indent=4)
        return ChatBot(Query)
    
if __name__ == "__main__":
    while True:
        user_input = input("Enter Your Question")
        print(ChatBot(user_input))
