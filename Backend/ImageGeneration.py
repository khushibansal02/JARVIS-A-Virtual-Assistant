import asyncio
import os
from random import randint
from PIL import Image
import requests
from dotenv import dotenv_values
from time import sleep

# Load API Key from .env
env_vars = dotenv_values(".env")
API_URL = "https://api-inference.huggingface.co/models/CompVis/stable-diffusion-v1-4"

headers = {
    "Authorization": f"Bearer {env_vars.get('HuggingFaceAPIKey')}"
}

# Function to open and display images based on its prompt
def open_images(prompt):
    folder_path = r"Data"
    prompt_formatted = prompt.replace(" ", "_")
    Files = [f"{prompt_formatted}{i}.jpg" for i in range(1, 5)]

    for jpg_files in Files:
        image_path = os.path.join(folder_path, jpg_files)
        try:
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1)
        except IOError:
            print(f"Unable to open: {image_path}")

# Async function to send API requests
async def query(payload):
    response = await asyncio.to_thread(requests.post, API_URL, headers=headers, json=payload)
    return response.content

# It generates images based on prompt
async def generate_images(prompt: str):
    tasks = []
    for _ in range(4):
        payload = {
            "inputs": f"{prompt}, quality=4k, sharpness=maximum, Ultra High details, high resolution, seed={randint(0, 1000000)}"
        }
        task = asyncio.create_task(query(payload))
        tasks.append(task)

    image_byte_list = await asyncio.gather(*tasks)

    for i, image_bytes in enumerate(image_byte_list):
        file_name = f"{prompt.replace(' ', '_')}{i + 1}.jpg"
        with open(os.path.join("Data", file_name), "wb") as f:
            f.write(image_bytes)

# Wrapper function to generate and open images
def GenerateImages(prompt: str):
    asyncio.run(generate_images(prompt))
    open_images(prompt)

# Main loop to check for file status and trigger image generation
while True:
    try:
        with open(r"Frontend\Files\ImageGeneration.data", "r") as f:
            Data = f.read()

        Prompt, Status = Data.split(",")

        if Status.strip() == 'True':
            print("Generating images...")
            GenerateImages(prompt=Prompt.strip())

            with open(r"Frontend\Files\ImageGeneration.data", "w") as f:
                f.write("False, False")

            break
        else:
            sleep(1)

    except Exception as e:
        pass
