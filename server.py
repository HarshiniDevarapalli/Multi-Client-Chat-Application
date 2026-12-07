import socket
import threading

HEADER = 64
PORT = 5050
SERVER = socket.gethostbyname(socket.gethostname())
ADDR = (SERVER, PORT)
FORMAT = 'utf-8'

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(ADDR)

clients = []

def receive_exact(conn, size):

    data = b''

    while len(data) < size:

        chunk = conn.recv(size - len(data))
        if not chunk:
            return None

        data += chunk

    return data


def broadcast(message, sender):

    msg_length = len(message)

    header = str(msg_length).encode(FORMAT)
    header += b' ' * (HEADER - len(header))

    packet = header + message

    for client in clients:
        if client != sender:
            try:
                client.sendall(packet)
            except OSError:
                pass

def handle_client(conn, addr):

    print(f"[NEW CONNECTION] {addr} connected.")

    while True:

        header = receive_exact(conn, HEADER)
        if header is None:
            break

        msg_length = int(header.decode(FORMAT).strip())
        msg = receive_exact(conn, msg_length)

        if msg is None:
            break

        message = msg.decode(FORMAT)

        print(f"[{addr}] {message}")
        broadcast(msg, conn)

    if conn in clients:
        clients.remove(conn)

        conn.close()
        print(f"[DISCONNECTED] {addr}")

def start():

    server.listen()

    print(f"[LISTENING] Server is listening on {SERVER}")

    while True:

        conn, addr = server.accept()

        clients.append(conn)

        thread = threading.Thread( target=handle_client, args=(conn, addr))
        thread.start()

start()


