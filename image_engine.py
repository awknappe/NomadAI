import os
import base64
from pathlib import Path
from openai import OpenAI

def generate_image(prompt):
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        print("OpenAI API key not configured.")
        return

    try:
        client = OpenAI(api_key=api_key)

        print("Nomad is creating your image...")
        result = client.images.generate(
            model="gpt-image-2.6-flare",
            prompt=prompt,
            size="1024x1024"
        )

        image_data = base64.b64decode(
            result.data[0].b64_json
        )

        folder = Path.home() / "nomad" / "generated_images"
        folder.mkdir(exist_ok=True)

        output = folder / "nomad_image.png"
        output.write_bytes(image_data)

        print(f"Image saved: {output}")

    except Exception as error:
        print(f"Image error: {error}")

if __name__ == "__main__":
    description = input("Describe your image: ")
    generate_image(description)
