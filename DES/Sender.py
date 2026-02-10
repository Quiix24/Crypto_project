import socket
from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import os

session_key_global = None  # Global session key shared between clients


# Function to read file content with error handling for file not found
def get_file_content(file_name, mode='rb'):
    if not os.path.exists(file_name):
        raise FileNotFoundError(f"The file '{file_name}' does not exist.")
    with open(file_name, mode) as f:
        return f.read()


# Function to write content to a file
def write_file_content(file_name, content, mode='wb'):
    with open(file_name, mode) as f:
        f.write(content)


# Function to request session key from KDC (Key Distribution Center)
def request_key_from_kdc(client_a, client_b):
    global session_key_global
    try:
        # KDC connection setup
        kdc_ip = '127.0.0.1'
        kdc_port = 9999
        kdc_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        kdc_socket.connect((kdc_ip, kdc_port))

        # Request the session key by sending client information
        kdc_socket.send(f'{client_a},{client_b}'.encode())
        response = kdc_socket.recv(2048)

        # Split the response into encrypted session keys
        encrypted_key_a, encrypted_key_b = response.split(b'||')

        # Decrypt session key for Client A using a master key
        iv = encrypted_key_a[:8]
        master_key_a = b'KeyA1234'  # Fixed master key (replace with dynamic/secure key in real use)
        cipher = DES.new(master_key_a, DES.MODE_CBC, iv)
        session_key_global = unpad(cipher.decrypt(encrypted_key_a[8:]), 8)

        print(f"Session key obtained: {session_key_global.hex()}")

        # Send the encrypted session key to Client B
        send_encrypted_key_to_b(encrypted_key_b)
        kdc_socket.close()
    except Exception as e:
        print(f"Error requesting key from KDC: {e}")


# Function to send the encrypted session key to Client B
def send_encrypted_key_to_b(encrypted_key_b):
    try:
        client_b_ip = '127.0.0.1'
        client_b_port = 8888
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((client_b_ip, client_b_port))
        client_socket.send(encrypted_key_b)

        # Wait for acknowledgment from Client B
        acknowledgment = client_socket.recv(1024)
        if acknowledgment == b'ACK':
            print("Session key successfully delivered to Client B.")
        client_socket.close()
    except Exception as e:
        print(f"Error sending encrypted key to Client B: {e}")


# Function to encrypt and send a message to Client B
def encrypt_and_send_message(message):
    try:
        # Generate random initialization vector (IV) for encryption
        iv = get_random_bytes(8)

        # Pad the message to make it a multiple of 8 bytes
        padded_message = pad(message.encode(), 8)

        # Create the DES cipher with the session key and IV
        cipher = DES.new(session_key_global, DES.MODE_CBC, iv)

        # Encrypt the message and concatenate IV with encrypted data
        encrypted_message = iv + cipher.encrypt(padded_message)

        # Send the encrypted message to Client B
        client_b_ip = '127.0.0.1'
        client_b_port = 8890
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((client_b_ip, client_b_port))
        client_socket.send(encrypted_message)
        client_socket.close()
        print("Message sent to Client B.")
    except Exception as e:
        print(f"Error sending message: {e}")


# Function to wait for and receive an encrypted message from Client A
def wait_for_message():
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(('0.0.0.0', 8890))  # Listen for incoming connections
        server.listen(5)
        print("Waiting for a message...")

        client_socket, addr = server.accept()
        encrypted_data = client_socket.recv(2048)

        # Separate IV and encrypted message
        iv, encrypted_message = encrypted_data[:8], encrypted_data[8:]

        # Decrypt the message using the session key
        cipher = DES.new(session_key_global, DES.MODE_CBC, iv)
        decrypted_message = unpad(cipher.decrypt(encrypted_message), 8).decode()

        print(f"Message received: {decrypted_message}")
        client_socket.close()
    except Exception as e:
        print(f"Error receiving message: {e}")


# User prompt to initiate either sending or receiving a message
def user_prompt(client_a, client_b):
    global session_key_global
    choice = input("Choose an action (send/wait): ").strip().lower()
    if choice == 'send':
        message = input("Enter the message to send: ")
        request_key_from_kdc(client_a, client_b)  # Request session key
        encrypt_and_send_message(message)  # Encrypt and send message
    elif choice == 'wait':
        print("Waiting for session key...")
        receive_key()  # Receive the session key from Client A
        wait_for_message()  # Wait for an incoming message
    else:
        print("Invalid choice. Exiting.")


# Function to receive the session key from Client A
def receive_key():
    global session_key_global
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(('0.0.0.0', 8888))  # Listen for incoming session key
        server.listen(5)
        client_socket, addr = server.accept()

        encrypted_key_a = client_socket.recv(2048)
        client_socket.send(b'ACK')  # Acknowledge the key receipt

        # Decrypt the received session key
        iv = encrypted_key_a[:8]
        master_key_a = b'KeyA1234'  # Same fixed master key (change it in real-world use)
        cipher = DES.new(master_key_a, DES.MODE_CBC, iv)
        session_key_global = unpad(cipher.decrypt(encrypted_key_a[8:]), 8)

        print(f"Session key received: {session_key_global.hex()}")
        client_socket.close()
    except Exception as e:
        print(f"Error receiving session key: {e}")


# Main function to start the program and initiate action
if __name__ == "__main__":
    client_a = "ClientA"
    client_b = "ClientB"
    user_prompt(client_a, client_b)  # Call user prompt to start interaction
