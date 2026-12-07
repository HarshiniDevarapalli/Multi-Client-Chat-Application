import socket
import threading

HEADER = 64
PORT = 5050
SERVER = socket.gethostbyname(socket.gethostname())
ADDR = (SERVER, PORT)
FORMAT = 'utf-8'

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(ADDR)

def receive_exact(size):
    data = b''
    while len(data) < size:
        chunk = client.recv(size - len(data))
        if not chunk:
            return None
        data += chunk
    return data

def send(msg):
    message = msg.encode(FORMAT)
    msg_length = len(message)

    send_length = str(msg_length).encode(FORMAT)
    send_length += b' ' * (HEADER - len(send_length))

    client.sendall(send_length)
    client.sendall(message)

def receive_messages():
    while True:
        header = receive_exact(HEADER)

        if header is None:
            break

        msg_length = int(header.decode(FORMAT).strip())
        msg = receive_exact(msg_length)

        if msg is None:
            break

        print("\n" + msg.decode(FORMAT))

    print("Disconnected from server.")

thread = threading.Thread(target=receive_messages, daemon=True)
thread.start()

while True:
    msg = input("Enter message: ")

    if msg.lower() == "quit":
        break

    send(msg)

client.close()