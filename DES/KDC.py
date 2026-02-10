import socket
import threading
from Crypto.Cipher import DES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

# Function to generate a new session key (8 bytes, as required by DES)
def generate_session_key():
    return get_random_bytes(8)  # DES uses an 8-byte key

# Function to handle communication with a client, including key generation and encryption
def handle_client(client_socket):
    try:
        # Receive message from the client, which includes the names of the two clients
        message = client_socket.recv(1024).decode('utf-8')
        client_a, client_b = message.split(',')  # Split the message to get both clients' names

        # Generate a new session key for encryption
        session_key = generate_session_key()
        iv = get_random_bytes(8)  # Generate an 8-byte IV for DES encryption

        # Pre-shared keys for each client (this simulates a setup from a trusted KDC)
        master_key_a = b'KeyA1234'  # For Client A
        master_key_b = b'KeyB1234'  # For Client B

        # Encrypt the session key separately for each client using their respective master keys
        cipher_a = DES.new(master_key_a, DES.MODE_CBC, iv)  # Create DES cipher for Client A
        encrypted_session_key_for_a = iv + cipher_a.encrypt(pad(session_key, 8))  # Encrypt and concatenate IV

        cipher_b = DES.new(master_key_b, DES.MODE_CBC, iv)  # Create DES cipher for Client B
        encrypted_session_key_for_b = iv + cipher_b.encrypt(pad(session_key, 8))  # Encrypt and concatenate IV

        # Send the encrypted session keys for both clients back to the client
        client_socket.send(encrypted_session_key_for_a + b'||' + encrypted_session_key_for_b)
    finally:
        # Close the client socket after handling the request
        client_socket.close()

# Function to start the KDC server and listen for incoming requests
def start_kdc():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # Create a TCP socket
    server.bind(('0.0.0.0', 9999))  # Bind to all available interfaces on port 9999
    server.listen(5)  # Listen for up to 5 connections
    print('KDC is running...')

    while True:
        # Accept incoming client connections
        client_socket, addr = server.accept()
        # Start a new thread to handle the client's request (to allow concurrency)
        client_handler = threading.Thread(target=handle_client, args=(client_socket,))
        client_handler.start()

# Run the KDC (Key Distribution Center) server
if __name__ == '__main__':
    start_kdc()
