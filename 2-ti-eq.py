"""Transformasi intensitas dan histogram equalization: algoritma manual."""
import argparse
import math
import numpy as np
from pcv_utils import PHOTO, read_image, gray, panel


def apply_lut(img, func):
    # Susun tabel transformasi 256 kemungkinan intensitas, lalu mapping piksel.
    lut = np.array([max(0, min(255, round(func(r)))) for r in range(256)], dtype=np.uint8)
    return lut[img]


def manual_histogram(img):
    hist = [0]*256
    for r in img.flat:
        hist[int(r)] += 1
    return hist


def manual_equalization(img):
    hist = manual_histogram(img)
    # CDF kumulatif dihitung manual: tidak memakai np.cumsum/np.histogram.
    cdf = [0]*256
    running = 0
    for k in range(256):
        running += hist[k]
        cdf[k] = running
    cdf_min = next(v for v in cdf if v > 0)
    n = img.size
    if n == cdf_min:  # citra konstan: tidak ada rentang untuk diperluas
        return img.copy()
    return apply_lut(img, lambda r: 255*(cdf[r]-cdf_min)/(n-cdf_min))


def contrast_stretch(img):
    hist = manual_histogram(img)
    rmin = next(k for k in range(256) if hist[k] > 0)
    rmax = next(k for k in range(255, -1, -1) if hist[k] > 0)
    if rmin == rmax:
        return img.copy()
    return apply_lut(img, lambda r: 255*(r-rmin)/(rmax-rmin))


def histogram_image(hist):
    """Gambar histogram sendiri dengan bilah NumPy (tanpa fungsi histogram)."""
    canvas = np.full((180, 256), 255, np.uint8)
    peak = max(hist)
    if peak:
        for k, count in enumerate(hist):
            length = round(count/peak*170)
            if length:
                canvas[179-length:179, k] = 35
    canvas[-1] = 0
    return canvas


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', default=PHOTO)
    p.add_argument('--gamma', type=float, default=0.5)
    p.add_argument('--brightness', type=int, default=45)
    p.add_argument('--threshold', type=int, default=128)
    p.add_argument('--output', default='02_ti_eq.png', help='Nama file hasil PNG di output_messi/')
    p.add_argument('--no-show', action='store_true')
    a = p.parse_args()
    if a.gamma <= 0 or not 0 <= a.threshold <= 255:
        p.error('gamma harus > 0 dan threshold harus 0..255')
    g = gray(read_image(a.image))  # grayscale dihitung dengan persamaan, bukan cvtColor
    negative = apply_lut(g, lambda r: 255-r)
    bright = apply_lut(g, lambda r: r+a.brightness)
    log = apply_lut(g, lambda r: 255*math.log1p(r)/math.log1p(255))
    gamma = apply_lut(g, lambda r: 255*(r/255)**a.gamma)
    threshold = apply_lut(g, lambda r: 255 if r >= a.threshold else 0)
    stretch = contrast_stretch(g)
    equal = manual_equalization(g)
    panel([('Original grayscale', g), ('Negative', negative), ('Brightness', bright),
           ('Log transform', log), (f'Gamma {a.gamma}', gamma), ('Threshold', threshold),
           ('Contrast stretching', stretch), ('Histogram equalization', equal),
           ('Histogram awal', histogram_image(manual_histogram(g))),
           ('Histogram equalization', histogram_image(manual_histogram(equal)))],
          a.output, not a.no_show, cols=5, title='Transformasi Intensitas & Equalization')
    print(f'Original: min={g.min()}, max={g.max()}')
    print(f'Equalized: min={equal.min()}, max={equal.max()}')
    print('Tidak memakai cv2.equalizeHist, cv2.LUT, np.histogram, atau np.cumsum.')


if __name__ == '__main__':
    main()
