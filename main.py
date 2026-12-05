import subprocess

def speak(message):
    print(message, flush=True)
    subprocess.run(
        ["termux-tts-speak", message],
        check=False
    )

speak("Welcome back. I'm Nomad.")
speak("Your personal AI assistant.")
speak("I'm ready. What are we working on today?")
