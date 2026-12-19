"""Buat video uji dari foto Messi: pan/zoom digital, bukan rekaman pertandingan."""
import cv2
import numpy as np
from pcv_utils import ASSETS, PHOTO, read_image


def main():
    image = read_image(PHOTO)
    h, w = image.shape[:2]
    path = ASSETS / 'messi_demo.avi'
    fps, frames = 12, 36
    size = (640, 360)
    codec = cv2.VideoWriter_fourcc(*'MJPG')
    writer = cv2.VideoWriter(str(path), codec, fps, size)
    if not writer.isOpened():
        writer.release()
        writer = cv2.VideoWriter('assets/messi_demo.avi', codec, fps, size)
    if not writer.isOpened():
        raise RuntimeError('Gagal membuat video demo.')
    try:
        for i in range(frames):
            # Zoom halus masuk dan keluar; crop tetap berasio 16:9.
            zoom = 1 + .20 * np.sin(np.pi * i / (frames-1))
            crop_w, crop_h = round(w / zoom), round(h / zoom)
            x, y = (w-crop_w)//2, (h-crop_h)//2
            frame = cv2.resize(image[y:y+crop_h, x:x+crop_w], size,
                               interpolation=cv2.INTER_AREA)
            writer.write(frame)
    finally:
        writer.release()
    print(f'Video uji: {frames} frame, {fps} fps, {size[0]}x{size[1]}, 3 detik.')


if __name__ == '__main__':
    main()
