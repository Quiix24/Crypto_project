from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
import sys
import os


# Function to generate RSA public and private keys
def generate_rsa_keys():
    # Generate a 2048-bit RSA key pair
    key = RSA.generate(2048)
    # Return the private key and public key
    return key.export_key(), key.publickey().export_key()


# Function to encrypt data using RSA public key and OAEP padding
def rsa_encrypt(data, public_key):
    # Create an RSA cipher object with the given public key and PKCS1_OAEP
    return PKCS1_OAEP.new(RSA.import_key(public_key)).encrypt(data)


# Function to decrypt encrypted data using RSA private key and OAEP padding
def rsa_decrypt(encrypted_data, private_key):
    try:
        # Create an RSA cipher object with the given private key and PKCS1_OAEP
        return PKCS1_OAEP.new(RSA.import_key(private_key)).decrypt(encrypted_data)
    except (ValueError, TypeError) as e:
        # Handle decryption errors and exit the program
        sys.exit(f"Decryption failed: {e}")


# Function to generate a Diffie-Hellman shared session key
def generate_diffie_hellman_shared_key():
    # Generate DH parameters using a generator of 2 and key size 2048
    parameters = dh.generate_parameters(generator=2, key_size=2048)
    # Generate a private key using DH parameters
    private_key = parameters.generate_private_key()
    # Generate the corresponding public key
    public_key = private_key.public_key()

    # Derive the shared session key using HKDF (HMAC-based Key Derivation Function)
    shared_session_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,  # Length of the shared session key
        salt=None,  # No salt used here
        info=b'session key'  # Context information for the key
    ).derive(private_key.exchange(public_key))  # Derive the shared key from the private key and other's public key

    return private_key, public_key, shared_session_key


# Function to read file data and handle file not found errors
def read_file(filepath, mode="rb"):
    try:
        with open(filepath, mode) as f:
            # Return the content of the file
            return f.read()
    except FileNotFoundError:
        # Handle file not found errors and exit
        sys.exit(f"File '{filepath}' not found.")


# Function to write data to a file
def write_file(filepath, data, mode="wb"):
    # Open the file and write the given data to it
    with open(filepath, mode) as f:
        f.write(data)


if __name__ == "__main__":
    # Ask the user whether they want to encrypt or decrypt data
    action = input("Encrypt or Decrypt? (encrypt/decrypt): ").strip().lower()

    if action == "encrypt":
        # Ask the user for the input file path to encrypt
        input_file = input("Path to file to encrypt: ").strip()
        # Read data from the input file
        data = read_file(input_file)

        # Generate RSA keys and a Diffie-Hellman shared session key
        private_key, public_key = generate_rsa_keys()
        _, _, shared_session_key = generate_diffie_hellman_shared_key()
        print(f"Shared session key derived: {shared_session_key.hex()}")

        # Encrypt the file data with the public RSA key
        encrypted_data = rsa_encrypt(data, public_key)

        # Write the encrypted data, private key, and public key to separate files
        write_file("encrypted_data.bin", encrypted_data)
        write_file("private_key.pem", private_key)
        write_file("public_key.pem", public_key)

        # Inform the user that the encryption process is complete
        print("Encryption complete. Files saved: 'encrypted_data.bin', 'private_key.pem', 'public_key.pem'.")

    elif action == "decrypt":
        # Ask the user for the encrypted file path and private key file path for decryption
        encrypted_file = input("Path to encrypted file: ").strip()
        private_key_file = input("Path to private key file: ").strip()

        # Read the encrypted data and private key from files
        encrypted_data = read_file(encrypted_file)
        private_key = read_file(private_key_file, mode="rb")

        # Decrypt the encrypted data using the private key
        decrypted_data = rsa_decrypt(encrypted_data, private_key)

        # Write the decrypted data to a new text file
        write_file("decrypted_data.txt", decrypted_data)

        # Inform the user that the decryption process is complete
        print("Decryption complete. File saved: 'decrypted_data.txt'.")

    else:
        # Handle invalid action input (not encrypt or decrypt)
        print("Invalid action. Choose 'encrypt' or 'decrypt'.")
