
import json
import os
import sys
import requests
from colorama import init, Fore, Style

init(autoreset=True)

SERVER_URL = "http://127.0.0.1:8000"

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def print_header():
    print(Fore.CYAN + Style.BRIGHT)
    print("=" * 50)
    print("              TIER 2 DASHBOARD")
    print("       Sensor Monitoring & Model Management")
    print("=" * 50 + Style.RESET_ALL)

def pause():
    input(Fore.YELLOW + "\nPress Enter to continue...")

def display_response(response):
    print("\n" + Fore.CYAN + "-" * 50)
    print("SERVER RESPONSE")
    print("-" * 50 + Style.RESET_ALL)
    print(f"Status Code : {response.status_code}")

    if response.ok:
        print(Fore.GREEN + "Status      : SUCCESS")
    else:
        print(Fore.RED + "Status      : FAILED")

    try:
        data = response.json()
        print("\nResponse Data:")
        print(json.dumps(data, indent=4))
    except ValueError:
        print("\nResponse Data:")
        print(response.text)

def send_payload():
    clear_screen()
    print_header()

    print(Fore.YELLOW + "\nSEND JSON SENSOR PAYLOAD")
    print("-" * 50)
    print("Paste your JSON payload (single line):")
    raw_payload = input("> ")

    try:
        payload = json.loads(raw_payload)
    except json.JSONDecodeError:
        print(Fore.RED + "\n[ERROR] Invalid JSON payload.")
        pause()
        return

    try:
        print(Fore.YELLOW + "\nSending payload to server...")

        response = requests.post(
            f"{SERVER_URL}/sync",
            json=payload,
            timeout=30
        )

        display_response(response)

    except requests.RequestException as e:
        print(Fore.RED + f"\n[ERROR] Could not connect to server: {e}")

    pause()


def trigger_retraining():
    clear_screen()
    print_header()

    print(Fore.YELLOW + "\nMODEL RETRAINING")
    print("-" * 50)

    confirm = input(
        Fore.YELLOW + "Are you sure you want to retrain the model? (y/n): "
    ).strip().lower()

    if confirm != "y":
        print(Fore.YELLOW + "\nRetraining cancelled.")
        pause()
        return

    try:
        print(Fore.YELLOW + "\nTriggering model retraining...")
        print("This may take some time. Please wait.\n")

        response = requests.post(
            f"{SERVER_URL}/retrain",
            timeout=300
        )

        display_response(response)

    except requests.RequestException as e:
        print(Fore.RED + f"\n[ERROR] Retraining request failed: {e}")

    pause()


def main():
    while True:
        clear_screen()
        print_header()

        print("\n" + Fore.WHITE + Style.BRIGHT + "MAIN MENU")
        print("-" * 50)
        print(Fore.CYAN + " [1] " + Fore.WHITE + "Send JSON sensor payload")
        print(Fore.CYAN + " [2] " + Fore.WHITE + "Trigger model retraining")
        print(Fore.CYAN + " [3] " + Fore.WHITE + "Exit")

        print("-" * 50)

        choice = input(Fore.YELLOW + "\nSelect an option: ").strip()

        if choice == "1":
            send_payload()

        elif choice == "2":
            trigger_retraining()

        elif choice == "3":
            clear_screen()
            print_header()
            print(Fore.GREEN + "\nDashboard closed successfully.")
            print("Exiting dashboard.\n")
            break

        else:
            print(Fore.RED + "\n[ERROR] Invalid option.")
            pause()


if __name__ == "__main__":
    main()
