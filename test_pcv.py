"""Uji numerik kecil agar algoritma manual terverifikasi."""
import importlib.util
from pathlib import Path
import numpy as np


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(file))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    intro = load('intro', '1-Intro.py')
    eq = load('eq', '2-ti-eq.py')
    spatial = load('spatial', '3-filter-spasial.py')
    color = load('color', '4-model-warna.py')
    morph = load('morph', '5-morphology.py')

    # Filter warna merah harus menerima merah dan menolak biru/hijau.
    bgr = np.array([[[0, 0, 255], [255, 0, 0], [0, 255, 0]]], np.uint8)
    mask, result = intro.filter_color(bgr, 'red')
    assert mask.tolist() == [[255, 0, 0]]
    assert result.tolist() == [[[0, 0, 255], [0, 0, 0], [0, 0, 0]]]

    img = np.array([[0, 0], [128, 255]], np.uint8)
    hist = eq.manual_histogram(img)
    assert sum(hist) == 4 and hist[0] == 2 and hist[128] == 1 and hist[255] == 1
    np.testing.assert_array_equal(eq.manual_equalization(img), img)
    img2 = np.array([[20, 20], [30, 40]], np.uint8)
    np.testing.assert_array_equal(eq.manual_equalization(img2), img)
    constant = np.full((3, 3), 80, np.uint8)
    np.testing.assert_array_equal(eq.manual_equalization(constant), constant)

    a = np.zeros((5, 5), np.uint8)
    a[2, 2] = 255
    smooth = spatial.correlation(a, np.ones((3, 3))/9)
    assert abs(smooth[2, 2] - 255/9) < 1e-8
    assert spatial.median_filter(a)[2, 2] == 0

    rng = np.random.default_rng(42)
    rgb = np.vstack([rng.random((1000, 3)), np.zeros((1, 3)), np.ones((1, 3)), np.eye(3)])
    for forward, inverse in [(color.rgb_to_cmyk, color.cmyk_to_rgb),
                             (color.rgb_to_hsi, color.hsi_to_rgb),
                             (color.rgb_to_hsv, color.hsv_to_rgb)]:
        np.testing.assert_allclose(inverse(forward(rgb)), rgb, atol=1e-9)
    np.testing.assert_allclose(color.rgb_to_cmyk(np.array([[0., 0., 0.]])), [[0, 0, 0, 1]])

    kernel = np.ones((3, 3), np.uint8)
    assert np.count_nonzero(morph.erosion(a, kernel)) == 0
    assert np.count_nonzero(morph.dilation(a, kernel)) == 9
    assert np.count_nonzero(morph.opening(a, kernel)) == 0
    hole = np.zeros((7, 7), np.uint8)
    hole[1:6, 1:6] = 255
    hole[3, 3] = 0
    assert morph.closing(hole, kernel)[3, 3] == 255
    print('PASS: intro, histogram/equalization, filter spasial, model warna, morphology')


if __name__ == '__main__':
    main()
