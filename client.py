import socket
import threading
import shutil
def go_to_bottom():
	rows = shutil.get_terminal_size().lines
	print(f"\033[2J\033[{rows};1H", end="", flush=True)   
from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout
COLORS = [91, 92, 93, 94, 95, 96]
RESET = "\033[0m"
def color_for(name):
	return COLORS[sum(map(ord, name)) % len(COLORS)]
def show(message):
	name, sep, text = message.partition(": ")
	if sep:
		print(f"\033[{color_for(name)}m{name}:{RESET} \033[97m{text}{RESET}")
	else:
		print(f"\033[90m{message}{RESET}")
PORT = 5050
IP = input("Enter the IP address of the server: ")
nickname = input("Choose a username: ")
running = True

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((IP, PORT))


def receive():
	while True:
		try:
			message = client.recv(1024).decode('utf-8')
		except OSError:
			break
		if  not message:
			break
		elif message == 'NICK':
			try:
				client.send(nickname.encode('utf-8'))
			except OSError:
				break
		else:
			show(message)
	client.close()
	if running:                     
			print("Disconnected from the server. Press /quit to exit.")



def write():
	global running
	session = PromptSession(erase_when_done=True, reserve_space_for_menu=0)
	with patch_stdout(raw=True):
		while True:
			try:
				text = session.prompt("Type your message > ")
			except (EOFError, KeyboardInterrupt):    # Ctrl+D / Ctrl+C act like /quit
				text = "/quit"
			if text.strip() == "":
				continue
			elif text == "/quit":
				running = False
				try:
					client.shutdown(socket.SHUT_RDWR)
					client.close()
				except OSError:
					pass
				break
			message = f"{nickname}: {text}"
			try:
				client.send(message.encode('utf-8'))
			except OSError:
				break

receive_thread = threading.Thread(target=receive)
receive_thread.start()
go_to_bottom()
receive_thread = threading.Thread(target=receive)
receive_thread.start()
write_thread = threading.Thread(target=write)
write_thread.start()