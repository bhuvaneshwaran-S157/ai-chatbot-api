from fastapi import FastAPI
from pydantic import BaseModel, ValidationError
from dotenv import load_dotenv
import os
import httpx
import asyncio

load_dotenv()
app=FastAPI()
API_KEY=os.getenv("GROQ_API_KEY")
URL="https://api.groq.com/openai/v1/chat/completions"

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {"message":"Welcome to AI Backend"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/chat")
async def send_message(request: ChatRequest):
    

    if not API_KEY:
        raise ValueError("GROQ_API_KEY not found in .env")

    headers = {
        "Authorization":f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model":"openai/gpt-oss-120b",
        "messages":[
            {
                "role":"user",
                "content": request.message
            }
        ]
    }

    async with httpx.AsyncClient(timeout=30.0) as client:

        for attempt in range(3):

            try:
                response = await client.post(
                    URL,
                    headers=headers,
                    json=data
                )

                if response.status_code == 503 and attempt < 2:
                    wait_time = 2 ** attempt
                    print(f"Groq overloaded. Retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                    continue

                response.raise_for_status()

                result = response.json()

                ai_response = result["choices"][0]["message"]["content"]

                print("Groq:", ai_response)
                return {
                    "user_message":request.message,
                    "ai_response":ai_response
                }

            except httpx.HTTPStatusError as e:
                print("API Error:", e.response.status_code)
                print(e.response.text)
                return

            except httpx.RequestError as e:
                print("Connection Error:", e)
                return

