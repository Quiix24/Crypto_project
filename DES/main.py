from Crypto.Cipher import DES
from Crypto.Random import get_random_bytes


# Function to read file content, defaulting to binary mode ('rb')
def get_file_content(file_name, mode='rb'):
    with open(file_name, mode) as f:
        # Return the content of the file
        return f.read()


# Function to write content to a file, defaulting to binary mode ('wb')
def write_file_content(file_name, content, mode='wb'):
    with open(file_name, mode) as f:
        # Write the content to the file
        f.write(content)


# Padding function to ensure data length is a multiple of 8 (required for DES)
def pad(data):
    pad_len = 8 - len(data) % 8  # Calculate padding length (to make data length multiple of 8)
    # Append padding bytes, where each byte contains the pad length
    return data + bytes([pad_len] * pad_len)


# Unpadding function to remove the padding after decryption
def unpad(data):
    # Get padding length (the last byte contains the padding length)
    pad_len = data[-1]
    # Remove the padding from the data
    return data[:-pad_len]


# Encrypt function to handle file encryption using DES (CBC mode)
def encrypt_file(file_path):
    # Read the content of the input file
    file_data = get_file_content(file_path)

    # Generate a random 8-byte key for DES encryption
    key = get_random_bytes(8)
    # Generate a random 8-byte Initialization Vector (IV) for CBC mode
    iv = get_random_bytes(8)

    # Pad the file data to make its size a multiple of 8 bytes
    padded_data = pad(file_data)

    # Initialize DES cipher in CBC mode using the generated key and IV
    cipher = DES.new(key, DES.MODE_CBC, iv)
    # Encrypt the padded file data
    encrypted_data = cipher.encrypt(padded_data)

    # Write the encrypted output (IV + encrypted data) to 'encrypted_output.txt'
    write_file_content('encrypted_output.txt', iv + encrypted_data)
    # Write the key to 'key.bin' for later use in decryption
    write_file_content('key.bin', key)

    print(f"Encryption complete, saved to 'encrypted_output.txt' and key to 'key.bin'")


# Decrypt function to handle decryption of the encrypted file using DES (CBC mode)
def decrypt_file(encrypted_file_path, key_file_path):
    # Read the first 8 bytes of the encrypted file (IV)
    iv, encrypted_data = get_file_content(encrypted_file_path)[:8], get_file_content(encrypted_file_path)[8:]
    # Read the encryption key from the key file
    key = get_file_content(key_file_path)

    # Initialize DES cipher in CBC mode using the key and IV for decryption
    cipher = DES.new(key, DES.MODE_CBC, iv)
    # Decrypt the encrypted data (still padded)
    decrypted_padded_data = cipher.decrypt(encrypted_data)
    # Remove padding from the decrypted data
    decrypted_data = unpad(decrypted_padded_data)

    # Write the decrypted data to 'decrypted_output.txt'
    write_file_content('decrypted_output.txt', decrypted_data)

    print(f"Decryption complete, saved to 'decrypted_output.txt'")


# Main function to drive the encryption/decryption workflow based on user input
def main():
    # Ask user to choose between file encryption or decryption
    choice = input("Choose the service:\n1. Encrypt file\n2. Decrypt file\nEnter your choice (1/2): ")

    if choice == '1':
        # Prompt user for file path to encrypt
        file_path = input("Enter the path of the text file to encrypt: ")
        # Encrypt the chosen file
        encrypt_file(file_path)
    elif choice == '2':
        # Prompt user for file paths for the encrypted file and the key file
        encrypted_file_path = input("Enter the path of the encrypted file: ")
        key_file_path = input("Enter the path of the key file: ")
        # Decrypt the chosen file
        decrypt_file(encrypted_file_path, key_file_path)
    else:
        # Handle invalid input (neither '1' nor '2')
        print("Invalid choice. Please choose 1 or 2.")


# Entry point for the script; execute main function if the script is run directly
if __name__ == '__main__':
    main()
