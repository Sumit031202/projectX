import requests

BASE_URL = "http://127.0.0.1:8000/chat"

print("=== Local Chatbot (FastAPI + Ollama) ===")
print("Type 'exit' or 'quit' to stop.\n")

while True:
    user_input = input("You: ").strip()
    if user_input.lower() in ["exit", "quit"]:
        print("Goodbye!")
        break

    try:
        payload = {"message": user_input}
        response = requests.post(BASE_URL, json=payload, timeout=60)
        if response.status_code == 200:
            data = response.json()
            print("Bot:", data.get("reply", "").strip(), "\n")
        else:
            print(f"[Error {response.status_code}] {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"[Connection error] {e}")
