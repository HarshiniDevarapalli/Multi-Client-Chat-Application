
import tkinter as tk
from tkinter import scrolledtext, messagebox
import socket
import threading

HEADER = 64
PORT = 5050
SERVER = socket.gethostbyname(socket.gethostname())
ADDR = (SERVER, PORT)
FORMAT = 'utf-8'

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

root = tk.Tk()
root.title("Socket Chat Application")
root.geometry("500x650")
root.configure(bg="#F1F5F9")
root.resizable(False, False)

header = tk.Frame(root, bg="#1E293B", height=80)
header.pack(fill="x")
header.pack_propagate(False)

title = tk.Label(
    header,
    text="Chat Room",
    font=("Arial", 20, "bold"),
    fg="white",
    bg="#1E293B"
)
title.pack(side="left", padx=20, pady=20)

status = tk.Label(
    header,
    text="● Connecting...",
    font=("Arial", 10),
    fg="#FACC15",
    bg="#1E293B"
)
status.pack(side="right", padx=20)

chat_frame = tk.Frame(root, bg="#F1F5F9")
chat_frame.pack(fill="both", expand=True, padx=15, pady=15)

chat_display = scrolledtext.ScrolledText(
    chat_frame,
    wrap=tk.WORD,
    font=("Arial", 11),
    bg="#FFFFFF",
    fg="#1E293B",
    relief="flat",
    padx=12,
    pady=12,
    state="disabled"
)
chat_display.pack(fill="both", expand=True)

chat_display.tag_config(
    "sent",
    foreground="#1D4ED8",
    justify="right",
    spacing1=8,
    spacing3=8
)

chat_display.tag_config(
    "received",
    foreground="#0F172A",
    justify="left",
    spacing1=8,
    spacing3=8
)

input_frame = tk.Frame(root, bg="#F1F5F9")
input_frame.pack(fill="x", padx=15, pady=(0, 15))

message_entry = tk.Entry(
    input_frame,
    font=("Arial", 12),
    relief="flat",
    bg="white",
    fg="#1E293B"
)
message_entry.pack(
    side="left",
    fill="x",
    expand=True,
    ipady=12,
    padx=(0, 10)
)

def display_message(message, tag):
    chat_display.configure(state="normal")
    chat_display.insert(tk.END, message + "\n", tag)
    chat_display.configure(state="disabled")
    chat_display.see(tk.END)

def receive_exact(size):
    data = b''

    while len(data) < size:
        chunk = client.recv(size - len(data))

        if not chunk:
            return None

        data += chunk

    return data

def receive_messages():
    while True:
        try:
            header = receive_exact(HEADER)

            if header is None:
                break

            msg_length = int(header.decode(FORMAT).strip())
            msg = receive_exact(msg_length)

            if msg is None:
                break

            message = msg.decode(FORMAT)
            root.after(0, display_message, message, "received")

        except (OSError, ValueError):
            break

    root.after(0, update_disconnected)

def update_disconnected():
    status.config(text="● Disconnected", fg="#F87171")
    message_entry.config(state="disabled")
    send_button.config(state="disabled")

def send_message(event=None):
    message = message_entry.get().strip()

    if not message:
        return

    try:
        encoded_message = message.encode(FORMAT)
        msg_length = len(encoded_message)

        send_length = str(msg_length).encode(FORMAT)
        send_length += b' ' * (HEADER - len(send_length))

        client.sendall(send_length + encoded_message)

        display_message("You: " + message, "sent")
        message_entry.delete(0, tk.END)

    except OSError:
        update_disconnected()

def close_connection():
    try:
        client.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass

    client.close()
    root.destroy()

send_button = tk.Button(
    input_frame,
    text="Send",
    font=("Arial", 11, "bold"),
    bg="#2563EB",
    fg="white",
    activebackground="#1D4ED8",
    activeforeground="white",
    relief="flat",
    padx=20,
    pady=10,
    command=send_message
)
send_button.pack(side="right")

message_entry.bind("<Return>", send_message)

try:
    client.connect(ADDR)
    status.config(text="● Connected", fg="#4ADE80")

    receive_thread = threading.Thread(
        target=receive_messages,
        daemon=True
    )
    receive_thread.start()

except OSError:
    status.config(text="● Connection Failed", fg="#F87171")
    messagebox.showerror(
        "Connection Error",
        "Could not connect to the server. Please start server.py first."
    )
    message_entry.config(state="disabled")
    send_button.config(state="disabled")

root.protocol("WM_DELETE_WINDOW", close_connection)

root.mainloop()
