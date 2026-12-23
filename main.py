import sys
from cli import commands, menu

def main():

    print("Welcome to WorkflowX CLI")
    if len(sys.argv) > 1:
        commands.main()
    else:
        menu.main_menu()

if __name__ == "__main__":
    main()