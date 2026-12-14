import shutil
import socket
import threading
from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout

PORT = 5050
COLORS = [91, 92, 93, 94, 95, 96]
RESET = "\033[0m"


def go_to_bottom():
    rows = shutil.get_terminal_size().lines
    print(f"\033[2J\033[{rows};1H", end="", flush=True)


def color_for(name):
    return COLORS[sum(map(ord, name)) % len(COLORS)]


def show(message):
    name, sep, text = message.partition(": ")
    if sep:
        print(f"\033[{color_for(name)}m{name}:{RESET} \033[97m{text}{RESET}")
    else:
        print(f"\033[90m{message}{RESET}")


def receive(client, session, stopped):
    try:
        with client.makefile("r", encoding="utf-8") as lines:
            for line in lines:
                message = line.rstrip("\n")
                if message.startswith(":prompt "):
                    session.message = message.removeprefix(":prompt ") + " > "
                    session.app.invalidate()
                else:
                    show(message)
    except (OSError, UnicodeError):
        pass
    if not stopped.is_set():
        stopped.set()
        print("Disconnected from the server. Press Enter to exit.")


def main():
    ip = input("Enter the IP address of the server: ")
    with socket.create_connection((ip, PORT)) as client:
        go_to_bottom()
        session = PromptSession(erase_when_done=True, reserve_space_for_menu=0)
        stopped = threading.Event()
        with patch_stdout(raw=True):
            reader = threading.Thread(target=receive, args=(client, session, stopped))
            reader.start()
            try:
                while not stopped.is_set():
                    text = session.prompt()
                    if text.strip() == "/quit" or stopped.is_set():
                        break
                    if text.strip():
                        client.sendall((text + "\n").encode("utf-8"))
            except (EOFError, KeyboardInterrupt, OSError):
                pass
            finally:
                stopped.set()
                try:
                    client.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                reader.join()


if __name__ == "__main__":
    main()
