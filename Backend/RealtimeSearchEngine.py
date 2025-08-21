from groq import Groq
from bs4 import BeautifulSoup
import requests
import datetime
from json import dump, load
from dotenv import dotenv_values
import os

# Load environment variables
env_vars = dotenv_values(".env")
Username = env_vars.get("Username", "User")
Assistantname = env_vars.get("Assistantname", "Assistant")
GroqAPIKey = env_vars.get("GroqAPIKey")

# Initialize Groq client
client = Groq(api_key=GroqAPIKey)

# System instruction
System = f"""Hello, I am {Username}. You are a very accurate and advanced AI chatbot named {Assistantname}, which has real-time up-to-date information from the internet.
*** Provide answers in a professional way. Use proper grammar, punctuation, and sentence structure. ***
*** Just answer the question based on the provided real-time data. ***"""

# Ensure chat log file exists
if not os.path.exists("Data/ChatLog.json"):
    os.makedirs("Data", exist_ok=True)
    with open("Data/ChatLog.json", "w") as f:
        dump([], f)

# Google Search and extract content (Optimized)
def GoogleSearch(query):
    try:
        from googlesearch import search
        results = list(search(query, num_results=3))
        Answer = "Real-time search snippets:\n[start]\n"
        for url in results:
            try:
                response = requests.get(url, timeout=5)
                soup = BeautifulSoup(response.content, 'html.parser')

                # Limit to 2 short paragraphs per site
                paragraphs = soup.find_all('p')
                content = ''
                for para in paragraphs[:2]:
                    text = para.get_text().strip()
                    if len(text) > 50:
                        content += text + "\n\n"

                if content.strip():
                    Answer += f"Source: {url}\n{content}\n\n"

            except Exception as e:
                Answer += f"Could not fetch content from {url}: {str(e)}\n\n"

        Answer += "[end]"
        return Answer[:1500]  # Hard cap to avoid token overflow

    except Exception as e:
        return f"[Search Error] {str(e)}"

# Clean output
def AnswerModifier(Answer):
    lines = Answer.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    return '\n'.join(non_empty_lines)

# Real-time system info
def Information():
    now = datetime.datetime.now()
    return (
        f"Use this real-time information if required:\n"
        f"Day: {now.strftime('%A')}\n"
        f"Date: {now.strftime('%d')}\n"
        f"Month: {now.strftime('%B')}\n"
        f"Year: {now.strftime('%Y')}\n"
        f"Time: {now.strftime('%H:%M:%S')}\n"
    )

# Main function to generate response
def RealtimeSearchEngine(prompt):
    # Load only last 3 exchanges (6 messages) from history
    with open("Data/ChatLog.json", "r") as f:
        history = load(f)
        messages = history[-6:]

    # Append user query
    messages.append({"role": "user", "content": prompt})

    # Get trimmed web content
    WebContent = GoogleSearch(prompt)

    # Minimal system + context
    SystemChatBot = [
        {"role": "system", "content": System},
        {"role": "system", "content": WebContent},
        {"role": "system", "content": Information()},
    ]

    all_messages = SystemChatBot + messages

    # Generate response from Groq
    completion = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=all_messages,
        temperature=0.7,
        max_tokens=1024,  # Reduced to fit 
        top_p=1,
        stream=True
    )

    Answer = ""
    for chunk in completion:
        if chunk.choices[0].delta.content:
            Answer += chunk.choices[0].delta.content

    Answer = Answer.strip().replace("</s>", "")
    messages.append({"role": "assistant", "content": Answer})

    # Save updated chat log
    with open("Data/ChatLog.json", "w") as f:
        dump(messages, f, indent=4)

    return AnswerModifier(Answer)

# Run interactively
if __name__ == "__main__":
    while True:
        query = input("Enter your query: ")
        print("\n" + RealtimeSearchEngine(query) + "\n")
