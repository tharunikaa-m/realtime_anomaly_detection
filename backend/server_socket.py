# backend/server_socket.py

import socket
import pickle
from detector import detect_packet  # Make sure this function returns the prediction
import threading

HOST = '0.0.0.0'  # Listen on all interfaces
PORT = 9999
END_MARKER = b"<END>"

def handle_client(conn, addr):
    print(f"[SERVER] Connected by {addr}")
    data = b""
    while True:
        try:
            packet = conn.recv(4096)
            if not packet:
                break
            data += packet
            if END_MARKER in data:
                parts = data.split(END_MARKER)
                packet_data = parts[0]
                data = b"".join(parts[1:])  # In case multiple messages are batched
                break
        except Exception as e:
            print(f"[SERVER] Error receiving data: {e}")
            conn.close()
            return

    try:
        packet_dict = pickle.loads(packet_data)
        print(f"[SERVER] Received Packet: {packet_dict}")
        result = detect_packet(packet_dict)
        print(f"[SERVER] Detection Result: {result}")
    except Exception as e:
        print(f"[SERVER] Error processing packet: {e}")

    conn.close()

def start_server():
    print(f"[SERVER] Starting server on port {PORT}...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        while True:
            conn, addr = s.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()

if __name__ == "__main__":
    start_server()

