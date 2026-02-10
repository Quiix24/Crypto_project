import socket
from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import os

# Global variable to store the session key shared between ClientA and ClientB
session_key_global = None

# Function to read the content of a file (for later use in encryption or decryption)
def get_file_content(file_name, mode='rb'):
    # Check if the file exists before attempting to read
    if not os.path.exists(file_name):
        raise FileNotFoundError(f"The file '{file_name}' does not exist.")
    # Open the file and return its content
    with open(file_name, mode) as f:
        return f.read()

# Function to write content to a file
def write_file_content(file_name, content, mode='wb'):
    # Write content to a file
    with open(file_name, mode) as f:
        f.write(content)

# Function to request a session key from the Key Distribution Center (KDC)
def request_key_from_kdc(client_b, client_a):
    global session_key_global
    try:
        # Establish connection with KDC on the specified IP and port
        kdc_ip = '127.0.0.1'
        kdc_port = 9999
        kdc_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        kdc_socket.connect((kdc_ip, kdc_port))

        # Send client identifiers to the KDC to request the session key
        kdc_socket.send(f'{client_b},{client_a}'.encode())
        response = kdc_socket.recv(2048)

        # Split the response into two encrypted session keys
        encrypted_key_b, encrypted_key_a = response.split(b'||')

        # Decrypt the session key for ClientB
        iv = encrypted_key_b[:8]  # The first 8 bytes represent the initialization vector
        master_key_b = b'KeyB1234'  # This is a static key for ClientB
        cipher = DES.new(master_key_b, DES.MODE_CBC, iv)  # Set up the DES cipher for CBC mode
        session_key_global = unpad(cipher.decrypt(encrypted_key_b[8:]), 8)  # Decrypt and unpad the session key
        print(f"Session key obtained: {session_key_global.hex()}")  # Print session key in hex format

        # Send the encrypted key for ClientA to ClientA via its socket
        send_encrypted_key_to_a(encrypted_key_a)
        kdc_socket.close()
    except Exception as e:
        print(f"Error requesting key from KDC: {e}")

# Function to send encrypted session key to Client A
def send_encrypted_key_to_a(encrypted_key_a):
    try:
        # Establish a connection with ClientA
        client_a_ip = '127.0.0.1'
        client_a_port = 8888
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((client_a_ip, client_a_port))

        # Send the encrypted key for ClientA
        client_socket.send(encrypted_key_a)

        # Wait for acknowledgment from ClientA
        acknowledgment = client_socket.recv(1024)
        if acknowledgment == b'ACK':
            print("Session key successfully delivered to Client A.")
        client_socket.close()
    except Exception as e:
        print(f"Error sending encrypted key to Client A: {e}")

# Function to encrypt and send a message to ClientA
def encrypt_and_send_message(message):
    try:
        iv = get_random_bytes(8)  # Generate a random initialization vector for CBC
        padded_message = pad(message.encode(), 8)  # Pad the message to ensure it is multiple of 8 bytes
        cipher = DES.new(session_key_global, DES.MODE_CBC, iv)  # Set up the DES cipher
        encrypted_message = iv + cipher.encrypt(padded_message)  # Encrypt the message with the session key and IV

        # Send the encrypted message to ClientA
        client_a_ip = '127.0.0.1'
        client_a_port = 8891
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((client_a_ip, client_a_port))
        client_socket.send(encrypted_message)
        client_socket.close()
        print("Message sent to Client A.")
    except Exception as e:
        print(f"Error sending message: {e}")

# Function to wait for an incoming message
def wait_for_message():
    try:
        # Set up the server to listen for messages from ClientB
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(('0.0.0.0', 8890))
        server.listen(5)
        print("Waiting for a message...")

        # Accept incoming connection and receive the encrypted message
        client_socket, addr = server.accept()
        encrypted_data = client_socket.recv(2048)
        iv, encrypted_message = encrypted_data[:8], encrypted_data[8:]  # Separate IV and encrypted message
        cipher = DES.new(session_key_global, DES.MODE_CBC, iv)  # Set up the DES cipher for decryption
        decrypted_message = unpad(cipher.decrypt(encrypted_message), 8).decode()  # Decrypt and unpad the message

        # Print the received (decrypted) message
        print(f"Message received: {decrypted_message}")
        client_socket.close()
    except Exception as e:
        print(f"Error receiving message: {e}")

# Function to handle user input and trigger actions based on the user's choice
def user_prompt(client_b, client_a):
    global session_key_global
    choice = input("Choose an action (send/wait): ").strip().lower()  # User can choose to send or wait
    if choice == 'send':
        message = input("Enter the message to send: ")  # User inputs message to send
        request_key_from_kdc(client_b, client_a)  # Request session key from KDC
        encrypt_and_send_message(message)  # Encrypt and send the message
    elif choice == 'wait':
        print("Waiting for session key...")  # Indicates waiting for key to be received
        receive_key()  # Receive the session key from ClientA
        wait_for_message()  # Wait to receive an encrypted message
    else:
        print("Invalid choice. Exiting.")  # If the user chooses something other than 'send' or 'wait'

# Function to receive the session key from Client A
def receive_key():
    global session_key_global
    try:
        # Set up the server to listen for the session key
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind(('0.0.0.0', 8888))
        server.listen(5)
        client_socket, addr = server.accept()

        # Receive the encrypted session key from Client A
        encrypted_key_b = client_socket.recv(2048)

        # Send acknowledgment back to Client A
        client_socket.send(b'ACK')

        # Decrypt the session key using DES and the master key for ClientB
        iv = encrypted_key_b[:8]  # The first 8 bytes are the initialization vector (IV)
        master_key_b = b'KeyB1234'  # Static master key used for decryption on ClientB
        cipher = DES.new(master_key_b, DES.MODE_CBC, iv)  # Set up the DES cipher
        session_key_global = unpad(cipher.decrypt(encrypted_key_b[8:]), 8)  # Decrypt and unpad the session key
        print(f"Session key received: {session_key_global.hex()}")  # Print the session key in hex format
        client_socket.close()
    except Exception as e:
        print(f"Error receiving session key: {e}")

# Main entry point of the script
if __name__ == "__main__":
    client_b = "ClientB"  # ClientB identifier
    client_a = "ClientA"  # ClientA identifier
    user_prompt(client_b, client_a)  # Start the user prompt to choose action
