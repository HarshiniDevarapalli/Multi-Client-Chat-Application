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

def handle_client(conn, addr):

    print(f"[NEW CONNECTION] {addr} connected.")
    connected = True

    while connected:
        msg_length = conn.recv(HEADER).decode(FORMAT)
        if msg_length:
            msg_length = int(msg_length)
            msg = conn.recv(msg_length).decode(FORMAT)

            if not msg:
                connected = False
                break

            print(msg)

    conn.close()
    print(f"[DISCONNECTED] {addr}")

    pass

def start():
    
    server.listen()

    print(f"[LISTENING] Server is listening on {SERVER}")

    while True:

        conn, addr = server.accept()

        clients.append(conn)

        thread = threading.Thread(
            target=handle_client,
            args=(conn, addr)
        )

        thread.start()

    pass


