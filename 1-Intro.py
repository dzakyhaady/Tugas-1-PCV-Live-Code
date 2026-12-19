"""Read/show image, HSV color filter untuk citra/video, dan tugas pekan ini."""
import argparse
from pathlib import Path
import cv2
import numpy as np
from pcv_utils import ASSETS, PHOTO, PHOTO_BRIGHT, PHOTO_LOW_CONTRAST, OUT, read_image, save_image, gray, panel

# Hue OpenCV uint8: 0..179 (red melintasi batas 180/0).
RANGES = {
    'red': [((0, 70, 50), (10, 255, 255)), ((170, 70, 50), (179, 255, 255))],
    'green': [((35, 60, 45), (85, 255, 255))],
    'blue': [((95, 70, 50), (135, 255, 255))],
    'yellow': [((18, 70, 80), (35, 255, 255))],
}


def filter_color(bgr, color):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    mask = np.zeros(hsv.shape[:2], np.uint8)
    for lo, hi in RANGES[color]:
        mask = cv2.bitwise_or(mask, cv2.inRange(hsv, np.array(lo), np.array(hi)))
    result = cv2.bitwise_and(bgr, bgr, mask=mask)
    return mask, result


def crop_extreme(g, size=8):
    """Ambil 8x8 non-overlap dengan mean terendah/tertinggi."""
    if min(g.shape) < size:
        raise ValueError('Ukuran citra harus minimal 8 x 8.')
    candidates = [(float(g[y:y+size, x:x+size].mean()), y, x)
                  for y in range(0, g.shape[0]-size+1, size)
                  for x in range(0, g.shape[1]-size+1, size)]
    _, yd, xd = min(candidates)
    _, yt, xt = max(candidates)
    return (yd, xd, g[yd:yd+size, xd:xd+size]), (yt, xt, g[yt:yt+size, xt:xt+size])


def analyze(paths):
    lines = [f'TUGAS PEKAN INI - Statistik {len(paths)} citra',
             'Statistik BGR dihitung dari semua channel; gray untuk intensitas.']
    if len(paths) < 3:
        lines.append('Catatan: tugas meminta 3 citra berbeda; tambahkan 2 foto lain untuk melengkapi statistik.')
    elif {Path(p).name for p in paths} >= {PHOTO_BRIGHT.name, PHOTO_LOW_CONTRAST.name}:
        lines.append('Catatan: citra terang dan kontras rendah merupakan variasi intensitas dari foto asli yang sama, bukan tiga pengambilan foto terpisah.')
    images = [read_image(p) for p in paths]
    for path, im in zip(paths, images):
        g = gray(im)
        lines += [f'\n{Path(path).name}',
                  f'  shape={im.shape}, dtype={im.dtype}, min={im.min()}, max={im.max()}, mean={im.mean():.2f}',
                  f'  grayscale: shape={g.shape}, dtype={g.dtype}, min={g.min()}, max={g.max()}, mean={g.mean():.2f}, rentang={int(g.max())-int(g.min())}']
    im = images[0]
    g = gray(im)
    lines.append(f'\nPOTONGAN 8 x 8 grayscale - {Path(paths[0]).name}')
    for name, (y, x, crop) in zip(['Gelap', 'Terang'], crop_extreme(g)):
        lines += [f'{name}, baris={y}, kolom={x}', str(crop),
                  f'Min={crop.min()}, max={crop.max()}, rentang={int(crop.max())-int(crop.min())}']
    h, w, c = im.shape
    bytes_per_value = im.dtype.itemsize
    raw = h*w*c*bytes_per_value
    file_size = Path(paths[0]).stat().st_size
    lines += ['\nUKURAN DATA MENTAH vs FILE',
              f'{h} x {w} x {c} x {bytes_per_value} byte = {raw} byte',
              f'Ukuran file = {file_size} byte',
              f'Rasio kompresi = {raw}/{file_size} = {raw/file_size:.2f}:1',
              f'Pengurangan ukuran = {(1-file_size/raw)*100:.2f}%']
    result = '\n'.join(lines)
    (OUT / 'laporan_intro.txt').write_text(result, encoding='utf-8')
    print(result)
    return images


def filter_video(source, color, show=True, max_frames=None, output_name='video_filter.avi'):
    if Path(output_name).name != output_name or not output_name.lower().endswith('.avi'):
        raise ValueError('Nama output video harus berupa nama file .avi, tanpa direktori.')
    source = int(source) if str(source).isdigit() else str(source)
    cap = cv2.VideoCapture(source)
    # Fallback untuk input video lokal pada Windows dengan path Unicode.
    if not cap.isOpened() and not isinstance(source, int):
        cap.release()
        cap = cv2.VideoCapture(str(Path(source).relative_to(Path.cwd())) if
                               Path(source).is_relative_to(Path.cwd()) else source)
    if not cap.isOpened():
        cap.release()
        raise RuntimeError(f'Gagal membuka video/kamera: {source}')
    fps = cap.get(cv2.CAP_PROP_FPS) or 20.0
    if not np.isfinite(fps) or fps <= 0:
        fps = 20.0
    writer = None
    count = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            mask, result = filter_color(frame, color)
            combined = np.hstack([frame, result])
            if writer is None:
                h, w = combined.shape[:2]
                writer = cv2.VideoWriter(str(OUT / output_name), cv2.VideoWriter_fourcc(*'MJPG'), fps, (w, h))
                if not writer.isOpened():
                    writer.release()
                    writer = cv2.VideoWriter(str(Path(OUT.name) / output_name), cv2.VideoWriter_fourcc(*'MJPG'), fps, (w, h))
                if not writer.isOpened():
                    raise RuntimeError('Gagal membuat video output.')
            writer.write(combined)
            count += 1
            if count == 1:
                save_image(OUT / '01_video_frame.png', combined)
            if show:
                cv2.imshow('Original | Filter warna (Q untuk keluar)', combined)
                if cv2.waitKey(max(1, int(1000/fps))) & 0xFF == ord('q'):
                    break
            if max_frames is not None and count >= max_frames:
                break
    finally:
        cap.release()
        if writer is not None:
            writer.release()
        if show:
            cv2.destroyAllWindows()
    print(f'{count} frame diproses. Hasil: {OUT.name}/{output_name}')
    return count


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=['image', 'video'], default='image')
    default_images = [PHOTO, PHOTO_BRIGHT, PHOTO_LOW_CONTRAST] if PHOTO_BRIGHT.is_file() and PHOTO_LOW_CONTRAST.is_file() else [PHOTO]
    p.add_argument('--images', nargs='+', default=default_images, help='Default: foto Messi asli dan dua variasi intensitas jika tersedia.')
    p.add_argument('--video', default='0', help='Path video atau 0 untuk webcam')
    p.add_argument('--color', choices=RANGES, default='red')
    p.add_argument('--no-show', action='store_true')
    p.add_argument('--max-frames', type=int)
    p.add_argument('--video-output', default='video_filter.avi', help='Nama file AVI di output_messi/')
    a = p.parse_args()
    if a.mode == 'video':
        filter_video(a.video, a.color, not a.no_show, a.max_frames, a.video_output)
    else:
        images = analyze(a.images)
        mask, result = filter_color(images[0], a.color)
        labels = {PHOTO.name: 'Foto asli', PHOTO_BRIGHT.name: 'Versi terang', PHOTO_LOW_CONTRAST.name: 'Versi kontras rendah'}
        items = [(labels.get(Path(path).name, f'Citra {i+1}'), image) for i, (path, image) in enumerate(zip(a.images, images))]
        items += [('Mask ' + a.color, mask), ('Filter ' + a.color, result)]
        panel(items, '01_intro.png', not a.no_show, title='Intro PCV')


if __name__ == '__main__':
    main()
