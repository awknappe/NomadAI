import json
import os
import subprocess
import time
from pathlib import Path
from openai import OpenAI

ROOT = Path(__file__).resolve().parent
MEMORY_FILE = ROOT / "nomad_memory.json"
MODEL = os.getenv("NOMAD_MODEL", "gpt-6.2-astra")
SYSTEM_PROMPT = """You are Nomad, a personal AI assistant.
Be direct, factual, practical and calm. Admit uncertainty.
Use saved memory only when relevant. Never claim an action you did not do."""

def load_env():
    path = ROOT / ".env"
    if path.exists():
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

def speak(message):
    print("\nNomad: " + message + "\n", flush=True)
    try:
        subprocess.run(["termux-tts-speak", message], check=False, timeout=60,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

def load_memory():
    try:
        data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_memory(items):
    MEMORY_FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

def voice_input():
    for attempt in range(1, 4):
        print("Listening... speak clearly after the microphone opens.")
        try:
            result = subprocess.run(
                ["termux-speech-to-text"],
                capture_output=True,
                text=True,
                check=False,
                timeout=90
            )
            spoken = (result.stdout or "").strip()
            error_text = ((result.stderr or "") + "\n" + spoken).strip()

            if result.returncode == 0 and spoken and "ERROR_NO_MATCH" not in spoken:
                return spoken

            if "ERROR_NO_MATCH" in error_text or not spoken:
                if attempt < 3:
                    print("No words were recognised. Try again.")
                    time.sleep(1)
                    continue
                print("Speech recognition returned no words after 3 attempts.")
                print("Check that Android speech recognition is available and has microphone access.")
                return ""

            print("Speech recognition failed:", error_text or "Unknown error")
            return ""
        except FileNotFoundError:
            print("The command termux-speech-to-text is missing.")
            print("Install the Termux:API Android app and run: pkg install termux-api")
            return ""
        except subprocess.TimeoutExpired:
            print("Speech input timed out.")
            return ""
    return ""

def chat(client):
    history = []
    memory = load_memory()
    speak("Nomad is ready. Type normally, or use slash voice to dictate.")
    while True:
        try:
            typed = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not typed:
            continue
        command, _, argument = typed.partition(" ")
        command = command.lower()
        if command in ("/exit", "/quit"):
            speak("Chat session ended.")
            break
        if command == "/help":
            print("Commands: /voice, /remember your note, /memory, /forget, /clear, /exit")
            continue
        if command == "/voice":
            typed = voice_input()
            if not typed:
                continue
            print("You (voice): " + typed)
            command, _, argument = typed.partition(" ")
            command = command.lower()
        if command == "/remember":
            if not argument.strip():
                print("Use: /remember the fact to save")
                continue
            memory.append(argument.strip())
            save_memory(memory)
            speak("Saved to local memory.")
            continue
        if command == "/memory":
            if memory:
                speak("Your saved memory contains " + str(len(memory)) + " notes.")
                for index, item in enumerate(memory, 1):
                    print(str(index) + ". " + item)
            else:
                speak("There are no saved memories yet.")
            continue
        if command == "/forget":
            if not memory:
                speak("There is no saved memory to clear.")
                continue
            confirm = input("Type DELETE to erase all saved memory: ").strip()
            if confirm == "DELETE":
                memory = []
                save_memory(memory)
                speak("Saved memory erased.")
            else:
                print("Memory was not changed.")
            continue
        if command == "/clear":
            history = []
            speak("Chat history cleared. Saved memory remains.")
            continue

        context = []
        if memory:
            context.append("User-approved saved memory:\n" + "\n".join("- " + item for item in memory))
        history.append({"role": "user", "content": typed})
        try:
            response = client.responses.create(
                model=MODEL,
                instructions=SYSTEM_PROMPT + ("\n\n" + "\n".join(context) if context else ""),
                input=history
            )
            answer = (response.output_text or "").strip() or "I did not receive a text response."
            history.append({"role": "assistant", "content": answer})
            history = history[-20:]
            speak(answer)
        except Exception as error:
            history.pop()
            print("Nomad API error:", error)

def image_studio():
    try:
        from menu_test import image_studio as open_image_studio
        open_image_studio()
    except ImportError as error:
        print("Image Studio could not load:", error)

def main():
    load_env()
    print("\n========== NOMAD AI ==========")
    print("1. Standard GPT Chat")
    print("2. Image Studio")
    print("3. Help")
    print("4. Exit")
    while True:
        choice = input("\nNomad > ").strip()
        if choice == "1":
            key = os.getenv("OPENAI_API_KEY")
            if not key:
                print("OPENAI_API_KEY is missing from .env")
                continue
            try:
                chat(OpenAI(api_key=key))
            except Exception as error:
                print("Could not start chat:", error)
        elif choice == "2":
            image_studio()
        elif choice == "3":
            print("Chat commands: /voice, /remember note, /memory, /forget, /clear, /exit")
            print("Memory is stored locally in nomad_memory.json, not committed to GitHub.")
        elif choice == "4":
            print("Nomad shutting down.")
            break
        else:
            print("Choose 1, 2, 3 or 4.")

if __name__ == "__main__":
    main()
