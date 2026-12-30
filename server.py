import socket
import threading

PORT = 5050
IP = "0.0.0.0"
MENU = "1. Group chat\n2. Private chat\n:prompt Choose 1 or 2"
GROUP = object()
PICK_USER = object()
users = []
users_lock = threading.Lock()


class User:
    def __init__(self, connection):
        self.connection = connection
        self.send_lock = threading.Lock() # This line is linked to line 10 "users_lock = threading.Lock()"
        self.name = None
        self.chat = None  # None in the menu, PICK_USER, GROUP, or another User

    def send(self, message):
        with self.send_lock:
            try:
                self.connection.sendall((message + "\n").encode("utf-8"))
                return True
            except OSError:
                return False


# returns the user if it exists or None if it doesn't exist
def find_user(name):
    for user in users:
        if user.name == name:
            return user
    return None

def broadcast(message):
    with users_lock:
        recipients = []
        for user in users:
            if user.chat is GROUP:
                recipients.append(user)
    for user in recipients:
        user.send(message)

def register(user, lines):
    user.send(":prompt Choose a username")
    for line in lines:
        name = line.strip()
        if not name or not name.isprintable() or ":" in name or name.startswith("/") or name.startswith("'"):
            user.send("Enter a username without a colon or leading slash.")
            continue
        with users_lock:
            if find_user(name) is None:
                user.name = name
                users.append(user)
                return True
        user.send("That username is taken. Please choose another.")
    return False

def leave_chat(user):
    previous = user.chat
    user.chat = None
    if previous is GROUP:
        broadcast(f"{user.name} left the group chat!")

def choose_chat(user, choice):
    if choice == "1":
        user.chat = GROUP
        broadcast(f"{user.name} joined the group chat!")
        user.send(":prompt Group")
    elif choice == "2":
        user.chat = PICK_USER
        with users_lock:
            others = [other.name for other in users if other is not user]
        user.send("Online: " + (", ".join(others) or "No other users yet"))
        user.send(":prompt Username (or /menu)")
    else:
        user.send("Please enter 1 or 2.")

def choose_peer(user, name):
    with users_lock:
        peer = find_user(name)
    if peer is user:
        user.send("Choose someone other than yourself.")
    elif peer is None:
        user.send("That user is not online. Try another name or type /menu.")
    else:
        user.chat = peer

        """ The user.chat attribute does not store his/her state
        , and rather stores the peer's object, which mean the sender can send a private message 
        to the peer without the peer having to quit the group chat"""

        user.send(f":prompt Private to {peer.name}")

def send_private(user, text):
    peer = user.chat
    with users_lock:
        online = peer in users
    message = f"[Private] {user.name}: {text}"
    if peer.chat is not user:
        message += f"\nTo reply privately, type /menu, choose 2 and enter {user.name}."
    if not online or not peer.send(message):
        user.send("Message not sent. That user disconnected. Type /menu to switch chats.")
        return
    user.send(f"[Private to {peer.name}] {user.name}: {text}")


def handle(connection):
    user = User(connection)
    with connection, connection.makefile("r", encoding="utf-8") as lines:
        try:
            if not register(user, lines):
                return
            user.send("Connected! Type /menu to switch chats or /quit to exit.")
            user.send(MENU)
            for line in lines:
                text = line.strip()
                if not text:
                    continue
                if text == "/menu":
                    leave_chat(user)
                    user.send(MENU)
                elif user.chat is None:
                    choose_chat(user, text)
                elif user.chat is PICK_USER:
                    choose_peer(user, text)
                elif user.chat is GROUP:
                    broadcast(f"{user.name}: {text}")
                else:
                    send_private(user, text)
        except (OSError, UnicodeError):
            pass
        finally:
            if user.name is not None:
                with users_lock:
                    users.remove(user)
                leave_chat(user)


def receive(server):
    while True:
        try:
            connection, address = server.accept()
        except OSError:
            return
        print(f"Connected with {address}")
        threading.Thread(target=handle, args=(connection,), daemon=True).start()


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((IP, PORT))
        server.listen()
        print(f"Server running on port: {PORT}")
        threading.Thread(target=receive, args=(server,), daemon=True).start()
        while input() != "SERVER SHUTDOWN":
            pass
        with users_lock:
            connected = users.copy()
        for user in connected:
            user.send("Server is shutting down...")
            try:
                user.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
    print("Server stopped.")


if __name__ == "__main__":
    main()
