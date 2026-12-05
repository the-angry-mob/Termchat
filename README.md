# Python Terminal Chat

A multi-client chat that runs in the terminal, built with raw TCP sockets and threads (no web framework). Usernames are colour-coded and the message prompt stays at the bottom of the screen.

## Features

- Many clients connected to one server at the same time
- Join and leave notices
- Colour-coded usernames (the same name has the same colour for everyone)
- Message prompt pinned to the bottom of the terminal
- Clean shutdown: `SERVER SHUTDOWN` on the server, `/quit` on the client

## Requirements

- Python 3.8 or newer
- The server uses only the standard library
- The client needs [`prompt_toolkit`](https://pypi.org/project/prompt-toolkit/)

## Installation

```bash
git clone https://github.com/<your-username>/python-terminal-chat.git
cd python-terminal-chat
pip install --break-system-packages -r requirements.txt
```

`--break-system-packages` installs into the system Python without a virtual
environment. Recent Ubuntu/Debian versions refuse system-wide pip installs
without it. If you prefer a virtual environment, drop the flag.

## Usage

### Start the server

```bash
python3 server.py
```

The server listens on port `5050` on all network interfaces.
Type `SERVER SHUTDOWN` in the server terminal to stop it.

### Start a client

```bash
python3 client.py
```

You will be asked for:

1. The server's IP address
2. A username

Which IP to enter:

| Where the client runs | IP to enter |
|---|---|
| Same computer as the server | `127.0.0.1` |
| Same network (Wi-Fi/LAN) | The server computer's local IP (`hostname -I`) |
| Over the internet | The server's public IP (see below) |

### Commands

| Where | Command | What it does |
|---|---|---|
| Client | `/quit` (or Ctrl+C / Ctrl+D) | Leave the chat |
| Server | `SERVER SHUTDOWN` | Tell everyone and stop the server |

## Playing over the internet

1. Give the server computer a fixed local IP (or a DHCP reservation in your router).
2. Forward **TCP port 5050** on your router to that computer.
3. Allow the port in the firewall: `sudo ufw allow 5050/tcp`
4. Friends enter your public IP when the client asks for the server address.

If your ISP puts you behind CGNAT, port forwarding will not work. Use a
VPN/tunnel such as Tailscale instead.

## How it works

- **Server:** the main thread waits for the shutdown command, one daemon thread
  accepts new connections, and each client gets its own daemon thread that
  waits on `recv()` and broadcasts what it receives.
- **Client:** one thread listens to the server and prints messages, another
  reads what you type. `prompt_toolkit` keeps the prompt at the bottom while
  incoming messages print above it.
- **Protocol:** plain text over TCP. After connecting, the server sends `NICK`,
  the client replies with its username, and chat lines look like `name: text`.
  Joins and leaves are plain-text notices.

## Limitations

- No encryption and no authentication. Do not use it on untrusted networks or
  send anything private.
- Duplicate usernames are not rejected.
- TCP has no message boundaries, so two messages sent very quickly can arrive
  glued together. Newline framing is not implemented yet.
- Each message is limited to 1024 bytes.

## Ideas for later

- Newline-delimited messages
- An `ERROR` flag to reject duplicate usernames
- Private messages and a `/users` command

## License

MIT
