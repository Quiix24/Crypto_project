# Cryptography Project

A comprehensive cryptography implementation featuring both DES (Data Encryption Standard) and RSA encryption algorithms. This project demonstrates secure communication protocols and cryptographic techniques commonly used in cybersecurity.

## 🔐 Features

- **DES Encryption**: Implementation of Data Encryption Standard with CBC mode
- **RSA Encryption**: Implementation of RSA public-key cryptography
- **Diffie-Hellman Key Exchange**: Secure key exchange protocol
- **Key Distribution Center (KDC)**: Centralized key management system
- **Sender/Receiver Architecture**: Complete communication simulation
- **File Encryption**: Encrypt and decrypt files using both algorithms

## 📁 Project Structure

```
├── DES/
│   ├── main.py          # Main DES encryption/decryption implementation
│   ├── KDC.py           # Key Distribution Center for DES
│   ├── Sender.py        # DES message sender implementation
│   ├── Receiver.py      # DES message receiver implementation
│   └── A_to_B.txt       # Sample message file
│
└── RSA/
    ├── RSA.py           # Main RSA encryption/decryption implementation
    ├── RSA_Diffie-Hellman.py  # RSA with Diffie-Hellman key exchange
    ├── Sender.py        # RSA message sender implementation
    ├── Receiver.py      # RSA message receiver implementation
    └── A_to_B.txt       # Sample message file
```

## 🚀 Getting Started

### Prerequisites

- Python 3.6+
- Required Python packages:
  ```bash
  pip install pycryptodome
  ```

### Installation

1. Clone the repository:
   ```bash
   git clone <your-repository-url>
   cd crypto-project
   ```

2. Install dependencies:
   ```bash
   pip install pycryptodome
   ```

## 🔧 Usage

### DES Encryption

1. Navigate to the DES directory:
   ```bash
   cd DES
   ```

2. Run the main DES program:
   ```bash
   python main.py
   ```

3. For sender/receiver simulation:
   ```bash
   python Sender.py   # In one terminal
   python Receiver.py # In another terminal
   ```

### RSA Encryption

1. Navigate to the RSA directory:
   ```bash
   cd RSA
   ```

2. Run the main RSA program:
   ```bash
   python RSA.py
   ```

3. For sender/receiver simulation:
   ```bash
   python Sender.py   # In one terminal
   python Receiver.py # In another terminal
   ```

4. For RSA with Diffie-Hellman:
   ```bash
   python RSA_Diffie-Hellman.py
   ```

## 📚 Algorithms Implemented

### DES (Data Encryption Standard)
- **Mode**: CBC (Cipher Block Chaining)
- **Key Size**: 64-bit (56-bit effective)
- **Block Size**: 64-bit
- **Features**: Padding, IV generation, secure random key generation

### RSA (Rivest-Shamir-Adleman)
- **Key Size**: 2048-bit
- **Padding**: PKCS1_OAEP
- **Features**: Key pair generation, public/private key encryption

### Diffie-Hellman Key Exchange
- Secure key exchange over insecure channels
- Integration with RSA for hybrid cryptography

## 🛡️ Security Features

- Secure random key generation
- Proper padding schemes (PKCS1_OAEP for RSA)
- Initialization Vector (IV) for CBC mode
- Error handling for cryptographic operations
- Key Distribution Center (KDC) for centralized key management

## 🧪 Testing

Sample files are provided in both directories (`A_to_B.txt`) to test the encryption and decryption functionality.

## 📝 Academic Context

This project was developed as part of a Cryptography course (Term 5) to demonstrate:
- Understanding of symmetric encryption (DES)
- Understanding of asymmetric encryption (RSA)
- Key management and distribution
- Secure communication protocols
- Practical implementation of cryptographic algorithms

## ⚠️ Disclaimer

This implementation is for educational purposes only. For production use, consider modern cryptographic libraries and algorithms like AES-256 and RSA-4096 or higher.

## 🤝 Contributing

This is an academic project. If you find improvements or optimizations, feel free to suggest them!

## 📄 License

This project is part of academic coursework and is intended for educational purposes.