from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
import sys


# Function to generate RSA public and private keys
def generate_rsa_keys():
    # Generate a 2048-bit RSA key pair
    key = RSA.generate(2048)
    # Export private and public keys
    private_key = key.export_key()
    public_key = key.publickey().export_key()
    return private_key, public_key


# Function to encrypt data using RSA and a public key
def rsa_encrypt(data, public_key):
    # Create a cipher object using the public key and PKCS1_OAEP
    cipher = PKCS1_OAEP.new(RSA.import_key(public_key))
    # Encrypt and return the data
    return cipher.encrypt(data)


# Function to decrypt encrypted data using RSA and a private key
def rsa_decrypt(encrypted_data, private_key):
    try:
        # Create a cipher object using the private key and PKCS1_OAEP
        cipher = PKCS1_OAEP.new(RSA.import_key(private_key))
        # Decrypt and return the data
        return cipher.decrypt(encrypted_data)
    except (ValueError, TypeError) as e:
        # Handle decryption errors and exit if failure occurs
        print(f"Decryption failed: {e}")
        sys.exit(1)


# Main program execution
if __name__ == "__main__":
    # Ask user whether they want to encrypt or decrypt data
    action = input("Do you want to encrypt or decrypt? (enter 'encrypt' or 'decrypt'): ").strip().lower()

    if action == "encrypt":
        # Ask for the file path to encrypt
        input_file = input("Enter the path to the file you want to encrypt: ").strip()

        try:
            # Open the file and read the data in binary mode
            with open(input_file, "rb") as f:
                data = f.read()
        except FileNotFoundError:
            # Handle file not found error
            print(f"File '{input_file}' not found.")
            sys.exit(1)

        # Generate RSA keys
        private_key, public_key = generate_rsa_keys()

        # Encrypt the data with the public key
        encrypted_data = rsa_encrypt(data, public_key)

        # Write encrypted data to a new binary file
        with open("encrypted_data.bin", "wb") as f:
            f.write(encrypted_data)

        # Save the private and public keys in PEM files
        with open("private_key.pem", "wb") as f:
            f.write(private_key)

        with open("public_key.pem", "wb") as f:
            f.write(public_key)

        # Confirm encryption success
        print("Data encrypted successfully. Check 'encrypted_data.bin', 'private_key.pem', and 'public_key.pem'.")

    elif action == "decrypt":
        # Ask for the file path to the encrypted file
        encrypted_file = input("Enter the path to the encrypted file: ").strip()
        # Ask for the path to the private key file
        private_key_file = input("Enter the path to the private key file: ").strip()

        try:
            # Open and read the encrypted file in binary mode
            with open(encrypted_file, "rb") as f:
                encrypted_data = f.read()
        except FileNotFoundError:
            # Handle file not found error
            print(f"File '{encrypted_file}' not found.")
            sys.exit(1)

        try:
            # Open and read the private key file in binary mode
            with open(private_key_file, "rb") as f:
                private_key = f.read()
        except FileNotFoundError:
            # Handle private key file not found error
            print(f"File '{private_key_file}' not found.")
            sys.exit(1)

        # Decrypt the encrypted data using the private key
        decrypted_data = rsa_decrypt(encrypted_data, private_key)

        # Write the decrypted data to a new text file
        with open("decrypted_data.txt", "wb") as f:
            f.write(decrypted_data)

        # Confirm decryption success
        print("Data decrypted successfully. Check 'decrypted_data.txt'.")

    else:
        # Handle invalid action input
        print("Invalid action. Please enter 'encrypt' or 'decrypt'.")
