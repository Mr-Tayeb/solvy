
import os
import httpx

from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Literal

load_dotenv()

app = FastAPI()

templates = Jinja2Templates(directory="../frontend")

API_KEY = os.getenv("OPENROUTER_API_KEY")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


# Data structure for incoming messages
class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]


# Render HTML
@app.get("/chat")
async def chat(request: Request):
    return templates.TemplateResponse(
        "chat.html",
        {"request": request}
    )


# Chat endpoint
@app.post("/chat")
async def chat(data: ChatRequest):

    if not API_KEY:
        raise HTTPException(
            status_code=500,
            detail="OpenRouter API key is missing"
        )

    if not data.messages:
        raise HTTPException(
            status_code=400,
            detail="No messages provided"
        )

    messages = [
        {
            "role": "system",
            "content": "You are a helpful AI assistant."
        }
    ]

    messages.extend(
        message.model_dump()
        for message in data.messages
    )

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "openrouter/free",
        "messages": messages
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:

            response = await client.post(
                OPENROUTER_URL,
                headers=headers,
                json=payload
            )

            response.raise_for_status()

            result = response.json()

            answer = result["choices"][0]["message"]["content"]

            return {"reply": answer}

    except httpx.HTTPStatusError as error:
        raise HTTPException(
            status_code=502,
            detail="OpenRouter returned an error. Check your model, API key and account credits."
        )

    except (httpx.RequestError, KeyError, IndexError, TypeError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Could not get a valid response from OpenRouter."
        )