"""Morfologi biner manual: erosi, dilasi, opening dan closing."""
import argparse
import numpy as np
from pcv_utils import PHOTO, read_image, gray, panel


def neighborhood(img, kernel):
    h, w = img.shape
    kh, kw = kernel.shape
    padded = np.pad(img, ((kh//2, kh//2), (kw//2, kw//2)), mode='constant', constant_values=0)
    return [padded[i:i+h, j:j+w] for i in range(kh) for j in range(kw) if kernel[i, j]]


def erosion(img, kernel):
    result = np.full_like(img, 255)
    for neighbor in neighborhood(img, kernel):
        # Semua area kernel harus foreground (255) untuk tetap foreground.
        result = np.minimum(result, neighbor)
    return result


def dilation(img, kernel):
    result = np.zeros_like(img)
    # Refleksikan structuring element sesuai definisi morfologi.
    for neighbor in neighborhood(img, kernel[::-1, ::-1]):
        result = np.maximum(result, neighbor)
    return result


def opening(img, kernel):
    return dilation(erosion(img, kernel), kernel)


def closing(img, kernel):
    return erosion(dilation(img, kernel), kernel)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', default=PHOTO)
    p.add_argument('--size', type=int, default=5)
    p.add_argument('--threshold', type=int, default=128)
    p.add_argument('--no-show', action='store_true')
    a = p.parse_args()
    if a.size < 1 or a.size % 2 == 0 or not 0 <= a.threshold <= 255:
        p.error('Ukuran kernel harus positif ganjil; threshold 0..255')
    g = gray(read_image(a.image))
    binary = np.where(g >= a.threshold, 255, 0).astype(np.uint8)
    kernel = np.ones((a.size, a.size), dtype=np.uint8)
    items = [('Original grayscale', g), ('Binary', binary),
             ('Erosion', erosion(binary, kernel)), ('Dilation', dilation(binary, kernel)),
             ('Opening', opening(binary, kernel)), ('Closing', closing(binary, kernel))]
    panel(items, '05_morphology.png', not a.no_show, cols=3, title=f'Morfologi - kernel {a.size}x{a.size}')
    for name, im in items[1:]:
        print(f'{name}: {np.count_nonzero(im)} piksel foreground')


if __name__ == '__main__':
    main()
