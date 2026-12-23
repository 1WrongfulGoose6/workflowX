import sys
from pathlib import Path
from cli import commands


def main_menu():
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
    WORKFLOWS_DIR = PROJECT_ROOT / "workflows"
    while True:
        print("Welcome to WorkflowX CLI")
        print("1. Run a workflow")
        print("2. List workflows")
        print("3. Exit")
        choice = input("Enter your choice: ").strip()
        if choice == "1":
            print("\033[2J\033[H", end="")
            workflow_path = input("Enter the path to the workflow TOML file: ")
            try:
                commands.cmd_run(workflow_path)
            except Exception as e:
                print(f"Workflow Failed: {e}")
            input("Press any key to return to the main menu...")
            print("\033[2J\033[H", end="")

        elif choice == "2":
            print("\033[2J\033[H", end="")
            print("Found Workflows:")
            for item in sorted(WORKFLOWS_DIR.glob("*.toml")):
                print(item.name)
            input("Press any key to return to the main menu...")
            print("\033[2J\033[H", end="")

        elif choice == "3":
            print("\033[2J\033[H", end="")
            print("Exiting...")
            sys.exit(0)
        else:
            print("Invalid choice. Please try again.")