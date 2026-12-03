import os
import socket

from dotenv import load_dotenv

load_dotenv()

HOST = os.getenv("SOCKET_HOST", "127.0.0.1")
PORT = 9000
SERVER_IP = os.getenv("SERVER_IP")


def handle_client(client_socket, client_address):
    client_ip, client_port = client_address

    print(f"\nClient connected: {client_ip}:{client_port}")

    # Determine whether the client is local or remote
    if client_ip in ("127.0.0.1", "::1", SERVER_IP):
        connection_type = "LOCAL"
    else:
        connection_type = "REMOTE"

    print(f"Connection type: {connection_type}")

    try:
        message = client_socket.recv(1024).decode("utf-8")
        print(f"Client message: {message}")

        client_socket.sendall(connection_type.encode("utf-8"))

    except Exception as error:
        print(f"Client communication error: {error}")

    finally:
        client_socket.close()
        print("Client disconnected")


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    server.bind((HOST, PORT))
    server.listen(5)

    print("FreelanceHub TCP Socket Server")
    print(f"Listening on {HOST}:{PORT}")

    try:
        while True:
            client_socket, client_address = server.accept()
            handle_client(client_socket, client_address)

    except KeyboardInterrupt:
        print("\nSocket server shutting down.")

    finally:
        server.close()


if __name__ == "__main__":
    start_server()
