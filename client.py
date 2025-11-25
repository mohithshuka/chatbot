# client.py
import requests

BASE = "http://localhost:8000"

# 1. create session
r = requests.post(f"{BASE}/sessions/create")
r.raise_for_status()
session_id = r.json()["session_id"]
print("Session:", session_id)

# 2. chat loop
while True:
    msg = input("You: ")
    if msg.lower() in ("exit", "quit"):
        break

    payload = {"session_id": session_id, "message": msg}
    r = requests.post(f"{BASE}/sessions/send", json=payload)
    if r.status_code != 200:
        print("Error:", r.text)
        break
    data = r.json()
    print("Gemini:", data["reply"])

# 3. end session (optional)
requests.post(f"{BASE}/sessions/end", json={"session_id": session_id})
print("Ended session.")
