import os
import subprocess
from pathlib import Path

from openai import OpenAI

# Load a local .env file without printing or exposing secrets.
def load_env():
    env_path = Path(__file__).resolve().parent / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and value:
            os.environ.setdefault(key, value)


load_env()

MODEL = os.getenv("NOMAD_MODEL", "gpt-6.2-astra")
SYSTEM_PROMPT = """You are Nomad, a personal AI assistant.
Be direct, factual, practical, and calm.
Do not pretend to know things you do not know.
State uncertainty clearly. Do not pressure the user or invent completed actions.
Keep ordinary replies concise unless detail is useful."""


def speak(message):
    """Print a reply and speak it when Termux TTS is available."""
    print(f"\nNomad: {message}\n", flush=True)
    try:
        subprocess.run(
            ["termux-tts-speak", message],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=60,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        # Text chat still works if Termux:API or TTS is unavailable.
        pass


def create_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Add it to the .env file in the Nomad folder."
        )
    return OpenAI(api_key=api_key)


def chat(client):
    history = []

    speak("Nomad chat is ready. Type your message, or type help for commands.")

    while True:
        try:
            user_text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not user_text:
            continue

        command = user_text.lower()

        if command in {"/exit", "/quit", "exit", "quit"}:
            speak("Chat session ended.")
            break

        if command in {"/help", "help"}:
            print(
                "\nCommands: /help, /clear, /exit\n"
                "Your messages are sent to the OpenAI API using the model "
                f"configured as {MODEL}.\n"
            )
            continue

        if command == "/clear":
            history.clear()
            speak("Conversation cleared.")
            continue

        history.append({"role": "user", "content": user_text})

        try:
            response = client.responses.create(
                model=MODEL,
                instructions=SYSTEM_PROMPT,
                input=history,
            )
            answer = (response.output_text or "").strip()
            if not answer:
                answer = "I didn't receive a text response. Try that again."

            history.append({"role": "assistant", "content": answer})

            # Keep the most recent ten exchanges to limit request size.
            if len(history) > 20:
                history = history[-20:]

            speak(answer)

        except Exception as error:
            # Remove the unanswered user message so a retry does not duplicate it.
            history.pop()
            print(f"\nNomad API error: {error}\n")
            print("Check your API key, API billing, internet connection, and NOMAD_MODEL setting.")


def image_studio():
    try:
        from menu_test import image_studio as open_image_studio
        open_image_studio()
    except ImportError as error:
        print(f"Image Studio could not load: {error}")
        print("Check that image_engine.py and menu_test.py are in the Nomad folder.")


def main():
    print("\n========== NOMAD AI ==========")
    print("Personal AI assistant")
    print("=============================\n")

    try:
        client = create_client()
    except Exception as error:
        client = None
        print(f"Setup notice: {error}")

    while True:
        print("\n1. Standard GPT Chat")
        print("2. Image Studio")
        print("3. Help")
        print("4. Exit")

        choice = input("\nNomad > ").strip()

        if choice == "1":
            if client is None:
                try:
                    load_env()
                    client = create_client()
                except Exception as error:
                    print(f"Setup error: {error}")
                    continue
            chat(client)

        elif choice == "2":
            image_studio()

        elif choice == "3":
            print(
                "\nNomad uses the OpenAI Responses API for chat and "
                "Termux:API text-to-speech for spoken replies.\n"
                "Commands inside chat: /help, /clear, /exit.\n"
                "Set OPENAI_API_KEY in .env. You can change the model with NOMAD_MODEL.\n"
                "Voice recognition, speaker verification, and long-term memory "
                "are not implemented in this version.\n"
            )

        elif choice == "4":
            print("\nNomad shutting down.")
            break

        else:
            print("\nChoose 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
