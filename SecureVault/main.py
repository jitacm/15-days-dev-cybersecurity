"""SecureVault interactive console."""

from encryption import decrypt_file, encrypt_file
from file_handler import get_file_information
from key_manager import WARNING, save_key

OPTIONS = (
    "Generate Encryption Key", "Encrypt a File", "Decrypt a File",
    "Display File Information", "Help and Instructions", "Exit Application",
)


def heading(title):
    """Separate each screen with a consistent title."""
    print("\n" + "=" * 52)
    print(title.center(52))
    print("=" * 52)


def display_menu():
    """Show available actions."""
    heading("SECUREVAULT  |  File Protection Utility")
    for number, label in enumerate(OPTIONS, 1):
        print(f"{number}. {label}")


def display_help():
    """Describe the workflow and the role of the secret key."""
    print("""
Use only local files you own or have permission to protect.
Enter file paths without quotation marks.
Spaces in folder and file names are supported.
Select one file up to 10 MB at a time.

PATH EXAMPLES

Windows:
  C:\\Users\\Student\\Documents\\My Files\\sample.txt

Relative path:
  samples/sample.txt

Do not type quotation marks around either path.

1. Choose a new .key path in a private folder outside the project.
   The key is a random secret used to lock and unlock the data.
2. Encryption makes an unreadable copy. Select samples/sample.txt
   and enter the key's path to create sample.txt.encrypted beside it.
3. Decryption checks the encrypted data and restores readable bytes.
   Select the .encrypted file and the same key to make a restored copy.
4. Inspect names and sizes without opening the contents.

Separate outputs protect against accidental data loss. The original
and restored files remain readable. Protect them separately.
Copy your key to private offline storage and test the backup on a
sample. A newly generated key cannot unlock earlier files.""")
    print(WARNING)

def handle_choice(choice):
    """Prompt for one operation at a time."""
    heading(OPTIONS[int(choice) - 1])
    if choice == "1":
        location = save_key(input("New key path (.key): "))
        print("Key generated successfully. Saved at:", location)
        print(WARNING)
    elif choice in ("2", "3"):
        prompt = "File to encrypt: " if choice == "2" else "Encrypted file: "
        source = input(prompt)
        key = input("Existing key path: ")
        if choice == "2":
            print("Encrypted file:", encrypt_file(source, key))
        else:
            print("Restored file:", decrypt_file(source, key))
        print("Success. Source file preserved.")
    elif choice == "4":
        for label, value in get_file_information(input("File path: ")).items():
            print(f"{label:<20} : {value}")
        print("A filename alone cannot confirm encryption.")
    else:
        display_help()


def main():
    """Return to the menu after input and file errors."""
    while True:
        display_menu()
        choice = input("Enter your choice: ").strip()
        if choice == "6":
            return
        if choice not in ("1", "2", "3", "4", "5"):
            print("Enter a number from 1 to 6.")
            continue
        try:
            handle_choice(choice)
        except FileExistsError:
            print("Destination already exists. Nothing was overwritten.")
        except PermissionError:
            print("Permission denied. Check file and folder access.")
        except FileNotFoundError:
            print("File or destination folder not found.")
        except (OSError, OverflowError):
            print("Check the path, disk space and hard link support.")
        except ValueError as error:
            print("Error:", error)


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
    print("SecureVault closed. Goodbye!")
