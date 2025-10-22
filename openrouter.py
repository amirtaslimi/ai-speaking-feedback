import requests
import os
API_KEY = os.getenv("OPENROUTER_API_KEY")
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "HTTP-Referer": "https://english-speaking-llm-feedback.com",  # Optional but recommended
    "X-Title": "MyApp - Chat Feature",            # Optional
    "Content-Type": "application/json"
}

data = {
    "model": "moonshotai/kimi-k2:free",  # Or any model listed on OpenRouter.ai
    "messages": [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Tell me a joke."}
    ]
}

response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers=headers,
    json=data
)

print(response.json())
