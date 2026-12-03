import socket
import sys

PORT = 9000
MESSAGE = "Hello from FreelanceHub client!"


def start_client():
    if len(sys.argv) > 1:
        server_ip = sys.argv[1]
    else:
        server_ip = "127.0.0.1"

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.settimeout(5)

    try:
        client.connect((server_ip, PORT))

        print(f"Connected to server: {server_ip}:{PORT}")

        client.sendall(MESSAGE.encode("utf-8"))

        response = client.recv(1024).decode("utf-8")

        print(f"Server response: {response}")

    except ConnectionRefusedError:
        print("Connection refused. Check whether the server is running.")

    except Exception as error:
        print(f"Client error: {error}")

    except socket.timeout:
        print("Connection timed out.")
    finally:
        client.close()


if __name__ == "__main__":
    start_client()
