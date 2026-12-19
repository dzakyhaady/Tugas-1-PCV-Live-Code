"""Dua variasi intensitas untuk studi perbandingan dari satu foto asli.

Variasi ini tidak mengubah objek/adegan dan bukan dua pengambilan foto baru.
"""
from pcv_utils import PHOTO, PHOTO_BRIGHT, PHOTO_LOW_CONTRAST, read_image, save_image, u8


def main():
    original = read_image(PHOTO)
    # Gamma < 1 dan sedikit offset untuk versi terang.
    bright = u8(255*(original.astype(float)/255)**0.35 + 25)
    # Kompresi rentang 0..255 menjadi 100..160 untuk kontras rendah.
    low_contrast = u8(100 + 60*original.astype(float)/255)
    save_image(PHOTO_BRIGHT, bright)
    save_image(PHOTO_LOW_CONTRAST, low_contrast)
    print('Dua variasi dari foto Messi asli tersimpan di assets/.')


if __name__ == '__main__':
    main()
