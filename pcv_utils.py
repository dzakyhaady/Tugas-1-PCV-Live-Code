"""Fungsi pendukung I/O dan visualisasi; bukan algoritma PCV."""
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
PHOTO = ASSETS / 'lionel-messi-football-hd-wallpaper-uhdpaper.com-512@0@i.jpg'
PHOTO_BRIGHT = ASSETS / 'messi_terang.png'
PHOTO_LOW_CONTRAST = ASSETS / 'messi_kontras_rendah.png'
OUT = ROOT / 'output_messi'
OUT.mkdir(exist_ok=True)


def read_image(path):
    # imdecode juga aman untuk path Windows yang mengandung karakter Unicode.
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f'File tidak ditemukan: {path}')
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f'Gagal membaca gambar: {path}')
    return img


def save_image(path, img):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, data = cv2.imencode(path.suffix, img)
    if not ok:
        raise IOError(f'Gagal menyimpan {path}')
    data.tofile(path)


def gray(bgr):
    # BGR dari OpenCV, luminance Y = .114 B + .587 G + .299 R.
    return np.rint(0.114*bgr[:, :, 0] + 0.587*bgr[:, :, 1] +
                   0.299*bgr[:, :, 2]).astype(np.uint8)


def u8(x):
    return np.clip(np.rint(x), 0, 255).astype(np.uint8)


def panel(items, filename, show=True, cols=3, title='PCV'):
    """items = [(label, BGR/grayscale uint8), ...]. Simpan montage PNG."""
    width, height = 360, 270
    rows = (len(items) + cols - 1) // cols
    canvas = np.full((rows*(height+36), cols*width, 3), 245, np.uint8)
    for k, (label, im) in enumerate(items):
        row, col = divmod(k, cols)
        if im.ndim == 2:
            im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
        scale = min(width/im.shape[1], height/im.shape[0])
        im = cv2.resize(im, (max(1, int(im.shape[1]*scale)),
                             max(1, int(im.shape[0]*scale))))
        x, y = col*width, row*(height+36)
        cv2.putText(canvas, label, (x+9, y+24), cv2.FONT_HERSHEY_SIMPLEX,
                    .57, (30, 30, 30), 1, cv2.LINE_AA)
        iy, ix = y+36+(height-im.shape[0])//2, x+(width-im.shape[1])//2
        canvas[iy:iy+im.shape[0], ix:ix+im.shape[1]] = im
    save_image(OUT / filename, canvas)
    if show:
        try:
            import matplotlib.pyplot as plt
            fig, axes = plt.subplots(rows, cols, figsize=(4*cols, 3*rows), squeeze=False)
            for ax in axes.flat:
                ax.axis('off')
            for ax, (label, im) in zip(axes.flat, items):
                ax.imshow(im, cmap='gray', vmin=0, vmax=255) if im.ndim == 2 else ax.imshow(im[:, :, ::-1])
                ax.set_title(label)
            fig.suptitle(title)
            fig.tight_layout()
            plt.show()
        except ImportError:
            print(f'Matplotlib belum terpasang; hasil tersimpan di {OUT.name}/.')
        except Exception as exc:
            print(f'Visualisasi interaktif tidak tersedia ({exc}); lihat {OUT.name}/.')

