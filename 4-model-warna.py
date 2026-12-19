"""Konversi manual RGB <-> CMYK, HSI, HSV. Semua channel bernilai 0..1."""
import argparse
import numpy as np
from pcv_utils import PHOTO, read_image, u8, panel


def rgb_to_cmyk(rgb):
    k = 1-np.max(rgb, axis=-1)
    safe = np.where(k < 1, 1-k, 1)
    cmy = (1-rgb-k[..., None])/safe[..., None]
    return np.concatenate((cmy, k[..., None]), axis=-1)


def cmyk_to_rgb(cmyk):
    return (1-cmyk[..., :3])*(1-cmyk[..., 3:4])


def rgb_to_hsi(rgb):
    r, g, b = np.moveaxis(rgb, -1, 0)
    total = r+g+b
    i = total/3
    s = np.where(total > 0, 1-3*np.minimum(np.minimum(r, g), b)/np.where(total > 0, total, 1), 0)
    denominator = np.sqrt(np.maximum((r-g)**2+(r-b)*(g-b), 0))
    cos_theta = .5*((r-g)+(r-b))/np.where(denominator > 1e-12, denominator, 1)
    theta = np.arccos(np.clip(cos_theta, -1, 1))
    h = np.where(b <= g, theta, 2*np.pi-theta)/(2*np.pi)
    h = np.where(denominator > 1e-12, h, 0)
    return np.stack((h, s, i), axis=-1)


def hsi_to_rgb(hsi):
    h, s, i = np.moveaxis(hsi, -1, 0)
    angle = (h % 1)*2*np.pi
    sector = np.minimum((angle/(2*np.pi/3)).astype(int), 2)
    a = angle-sector*(2*np.pi/3)
    low = i*(1-s)
    high = i*(1+s*np.cos(a)/np.cos(np.pi/3-a))
    middle = 3*i-low-high
    r = np.select([sector == 0, sector == 1], [high, low], default=middle)
    g = np.select([sector == 0, sector == 1], [middle, high], default=low)
    b = np.select([sector == 0, sector == 1], [low, middle], default=high)
    return np.clip(np.stack((r, g, b), axis=-1), 0, 1)


def rgb_to_hsv(rgb):
    r, g, b = np.moveaxis(rgb, -1, 0)
    maxc, minc = np.max(rgb, axis=-1), np.min(rgb, axis=-1)
    delta = maxc-minc
    safe = np.where(delta > 0, delta, 1)
    h = np.where(maxc == r, ((g-b)/safe) % 6,
                 np.where(maxc == g, (b-r)/safe+2, (r-g)/safe+4))/6
    h = np.where(delta > 0, h, 0)
    s = np.where(maxc > 0, delta/np.where(maxc > 0, maxc, 1), 0)
    return np.stack((h, s, maxc), axis=-1)


def hsv_to_rgb(hsv):
    h, s, v = np.moveaxis(hsv, -1, 0)
    h6 = (h % 1)*6
    sector = np.floor(h6).astype(int) % 6
    c = v*s
    x = c*(1-np.abs(h6 % 2-1))
    zero = np.zeros_like(c)
    # Sektor hue 0..5: (C,X,0), (X,C,0), ...
    r = np.choose(sector, [c, x, zero, zero, x, c])
    g = np.choose(sector, [x, c, c, x, zero, zero])
    b = np.choose(sector, [zero, zero, x, c, c, x])
    return np.stack((r, g, b), axis=-1)+(v-c)[..., None]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image', default=PHOTO)
    p.add_argument('--no-show', action='store_true')
    a = p.parse_args()
    bgr = read_image(a.image)
    rgb = bgr[:, :, ::-1].astype(float)/255
    cmyk, hsi, hsv = rgb_to_cmyk(rgb), rgb_to_hsi(rgb), rgb_to_hsv(rgb)
    items = [('Original RGB', bgr)]
    for model, values, channels, inverse in [('RGB', rgb, 'RGB', lambda x: x),
                                            ('CMYK', cmyk, 'CMYK', cmyk_to_rgb),
                                            ('HSI', hsi, 'HSI', hsi_to_rgb),
                                            ('HSV', hsv, 'HSV', hsv_to_rgb)]:
        for ch, mat in zip(channels, np.moveaxis(values, -1, 0)):
            items.append((f'{model}: {ch}', u8(255*mat)))
        if model != 'RGB':
            recon = inverse(values)
            items.append((f'{model} -> RGB', u8(recon[:, :, ::-1]*255)))
            print(f'{model} round-trip max error: {np.max(np.abs(rgb-recon))*255:.8f} tingkat intensitas')
    panel(items, '04_model_warna.png', not a.no_show, cols=4, title='Model Warna: RGB, CMYK, HSI, HSV')
    print('Channel H dinormalisasi 0..1 (ekuivalen 0..360 derajat).')


if __name__ == '__main__':
    main()
