import socket
import threading

is_server_running = True
PORT = 5050
IP = socket.gethostbyname(socket.gethostname())

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((IP, PORT))
server.listen()
print(f"Server running on {IP}:{PORT}")
clients = []
nicknames = []

def shutdown():
	broadcast("Server is shutting down...")
	for client in clients[:]:
		client.close()
	server.close()
	print("Server stopped.")


def broadcast(message):
	if isinstance(message, bytes):
		text = message.decode('utf-8')
	else:
		text = message
	for client in clients[:]:
		try:
			client.send(text.encode('utf-8'))
		except OSError:
			pass

def handle(client):
	while True:
		try:
			message = client.recv(1024)
			if not message:         
				break
			broadcast(message)
		except OSError:
			break
	if client in clients:
				index = clients.index(client)
				clients.pop(index)
				left_nickname = nicknames.pop(index)
				client.close()
				broadcast(f"{left_nickname} left the chat !")
def admin_command(): 
	while True:
		text = input("")
		if text == 'SERVER SHUTDOWN':
			shutdown()
			break


def receive():
	while True:
		try:
			client, address = server.accept()
		except OSError:             
			break
		print(f"Connected with {address}") 
		client.send("NICK".encode('utf-8')) # get the username
		nickname = client.recv(1024).decode('utf-8')  

		client.send('Connected to the server !'.encode('utf-8')) 
		nicknames.append(nickname)
		clients.append(client)
		broadcast(f"{nickname} joined the chat !") 

		
		threading.Thread(target=handle, args=(client,), daemon=True).start()
print("\n\n---------------THE SERVER IS STARTING---------------")

threading.Thread(target=receive, daemon=True).start()
admin_command()
