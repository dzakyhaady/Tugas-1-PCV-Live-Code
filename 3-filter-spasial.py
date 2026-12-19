"""Filter spasial manual: mean, Gaussian, median, sharpening, Laplacian, Sobel."""
import argparse
import numpy as np
from pcv_utils import PHOTO, read_image, gray, u8, panel


def correlation(img, kernel):
    """Sliding kernel (korelasi): jumlah produk nilai tetangga dan bobot."""
    kh, kw = kernel.shape
    h, w = img.shape
    padded = np.pad(img.astype(float), ((kh//2, kh//2), (kw//2, kw//2)), mode='edge')
    result = np.zeros((h, w), dtype=float)
    for i in range(kh):
        for j in range(kw):
            result += kernel[i, j]*padded[i:i+h, j:j+w]
    return result


def median_filter(img, size=3):
    h, w = img.shape
    pad = size//2
    padded = np.pad(img, pad, mode='edge')
    neighbors = [padded[i:i+h, j:j+w] for i in range(size) for j in range(size)]
    ordered = np.sort(np.stack(neighbors, axis=0), axis=0)
    return ordered[size*size//2]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', default=PHOTO)
    p.add_argument('--no-show', action='store_true')
    a = p.parse_args()
    g = gray(read_image(a.image))
    # Salt-and-pepper noise untuk memperlihatkan kelebihan median.
    rng = np.random.default_rng(42)
    noise = rng.random(g.shape)
    noisy = g.copy()
    noisy[noise < .025] = 0
    noisy[noise > .975] = 255
    mean = np.ones((3, 3))/9
    gaussian = np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]])/16
    sharpen = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    laplacian = np.array([[0, -1, 0], [-1, 4, -1], [0, -1, 0]])
    sobel_x = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
    sobel_y = sobel_x.T
    gx, gy = correlation(g, sobel_x), correlation(g, sobel_y)
    panel([('Original', g), ('Salt & pepper noise', noisy),
           ('Mean 3x3 (noisy)', u8(correlation(noisy, mean))),
           ('Gaussian 3x3 (noisy)', u8(correlation(noisy, gaussian))),
           ('Median 3x3 (noisy)', median_filter(noisy)),
           ('Sharpening', u8(correlation(g, sharpen))),
           ('Laplacian |response|', u8(np.abs(correlation(g, laplacian)))),
           ('Sobel magnitude', u8(np.hypot(gx, gy)))],
          '03_filter_spasial.png', not a.no_show, cols=4, title='Filter Spasial')
    print('Mean, Gaussian, median, sharpening, Laplacian, Sobel selesai.')


if __name__ == '__main__':
    main()
