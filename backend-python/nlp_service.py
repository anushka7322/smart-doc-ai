from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def detect_intent(user_text:str) -> str:
    client = Groq(api_key=GROQ_API_KEY)

    response=client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": """You are an intent classifier. 
                Classify the user's message into exactly ONE of these intents:
                - search: user wants to find information
                - summarize: user wants a summary
                - question: user wants to ask a specific question
                - greeting: user is greeting
                Reply with ONLY the intent word, nothing else."""
            },
            {
                "role" :"user",
                "content": user_text
            }
        ],
        model="llama-3.3-70b-versatile",
        max_tokens=10
    )

    intent = response.choices[0].message.content.strip().lower()
    print(f"Detected intent: {intent}")
    return intent

def process_with_intent(question: str) -> dict:
    intent = detect_intent(question)

    return {
        "intent": intent,
        "message": f"Detected as: {intent} request"
    }