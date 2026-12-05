from image_engine import generate_image

def image_studio():
    while True:
        print("\n====== NOMAD IMAGE STUDIO ======")
        print("1. Generate an image")
        print("2. Edit an image")
        print("3. Tattoo design studio")
        print("4. Logo and album artwork")
        print("5. Return to main menu")

        choice = input("\nImage Studio > ").strip()

        if choice == "1":
            prompt = input("\nDescribe the image you want: ")
            if prompt.strip():
                generate_image(prompt)

        elif choice == "2":
            print("\nImage editing will be added next.")

        elif choice == "3":
            print("\nTattoo design studio selected.")

        elif choice == "4":
            print("\nArtwork studio selected.")

        elif choice == "5":
            break

        else:
            print("\nInvalid choice.")


def main():
    while True:
        print("\n====== WELCOME TO NOMAD ======")
        print("1. Standard Chat")
        print("2. Image Studio")
        print("3. Settings")
        print("4. Help")
        print("5. Exit")

        choice = input("\nNomad > ").strip()

        if choice == "1":
            print("\nStandard Chat selected.")

        elif choice == "2":
            image_studio()

        elif choice == "3":
            print("\nSettings coming soon.")

        elif choice == "4":
            print("\nNomad AI - Your personal assistant.")

        elif choice == "5":
            print("\nNomad shutting down.")
            break

        else:
            print("\nInvalid choice.")


if __name__ == "__main__":
    main()
