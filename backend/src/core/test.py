from .utils import load_image, save_image
from .encrypt import encrypt_image
from .decrypt import decrypt_image

def main():
    img = load_image("datasets/pepper.png")
    cipher, meta = encrypt_image(img, block_size=8)
    dec = decrypt_image(cipher, meta)

    save_image("backend/results/lena_cipher.png", cipher)
    save_image("backend/results/lena_decrypted.png", dec)

    print("Original shape:", img.shape)
    print("Decrypted shape:", dec.shape)
    print("Exact match:", (img == dec).all())

if __name__ == "__main__":
    main()
