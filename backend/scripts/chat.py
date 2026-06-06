import os
import csv
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", "..", ".env"))

CREDENTIALS_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "credentials.txt")


def load_credentials():
    credentials = {}
    with open(CREDENTIALS_PATH, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            credentials[row["username"]] = row["password"]
    return credentials


def login():
    credentials = load_credentials()
    while True:
        username = input("Username: ").strip()
        password = input("Password: ").strip()
        if credentials.get(username) == password:
            print(f"\nWelcome, {username}!\n")
            return username
        else:
            print("Invalid username or password. Try again.\n")


def chat(username):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    messages = [
        {"role": "system", "content": f"The user's name is {username}. You are a helpful customer service assistant."}
    ]

    print("Chat started. Type 'exit' to quit.\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "exit":
            print("Goodbye!")
            break
        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
        )

        reply = response.choices[0].message.content
        messages.append({"role": "assistant", "content": reply})
        print(f"Assistant: {reply}\n")


if __name__ == "__main__":
    username = login()
    chat(username)
