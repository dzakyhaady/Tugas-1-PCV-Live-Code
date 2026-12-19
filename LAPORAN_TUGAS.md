# Laporan tugas pekan ini — Pengolahan Citra dan Video

**Nama:** ____________________  
**NRP:** ____________________

Foto utama: `lionel-messi-football-hd-wallpaper-uhdpaper.com-512@0@i.jpg`, diberikan oleh mahasiswa. Dua citra pembanding merupakan variasi intensitas dari foto yang sama (bukan dua foto hasil pengambilan terpisah). Apabila dosen mengharuskan tiga pengambilan foto yang berbeda, ganti variasi tersebut dengan dua foto lain dan jalankan ulang `1-Intro.py --images ...`.

## 1. Lingkungan dan uji pembacaan citra

Program menggunakan Python, NumPy, OpenCV, dan Matplotlib (untuk visualisasi interaktif). Foto berhasil dibaca sebagai citra BGR tiga channel. Pengujian dilakukan dengan Python 3.14, NumPy 2.5.5, dan OpenCV 5.1.0; Matplotlib belum tersedia pada interpreter yang diuji, sehingga program dijalankan tanpa GUI dan hasilnya disimpan dalam PNG.

![Hasil pembacaan dan filter warna](output_messi/01_intro.png)

## 2. Statistik tiga citra

Citra terang dibentuk menggunakan transformasi gamma 0,35 dengan penambahan intensitas 25 dan pembatasan ke 0–255. Citra kontras rendah dibentuk dengan memetakan rentang intensitas ke 100–160. Citra asli relatif gelap, berdasarkan rata-rata grayscale 59,70.

| Citra | Shape BGR | Dtype | Min | Max | Rata-rata |
|---|---|---|---:|---:|---:|
| Foto asli (gelap) | (1080, 1920, 3) | uint8 | 0 | 255 | 62,06 |
| Versi terang | (1080, 1920, 3) | uint8 | 25 | 255 | 155,22 |
| Versi kontras rendah | (1080, 1920, 3) | uint8 | 100 | 160 | 114,60 |

Statistik intensitas grayscale memberikan gambaran luminans yang lebih langsung:

| Citra | Min | Max | Rata-rata | Rentang (max−min) |
|---|---:|---:|---:|---:|
| Foto asli | 0 | 255 | 59,70 | 255 |
| Versi terang | 25 | 255 | 152,28 | 230 |
| Versi kontras rendah | 100 | 160 | 114,05 | 60 |

Foto asli didominasi area gelap, meskipun sebagian piksel mencapai 255. Versi terang memiliki rata-rata terbesar, sedangkan versi kontras rendah memiliki rentang intensitas terkecil sehingga perbedaan kecerahan antarbagian lebih sedikit.

## 3. Potongan 8 × 8 piksel

Program mencari blok 8×8 non-overlap yang memiliki rata-rata intensitas terendah dan tertinggi dalam **foto asli**, setelah konversi grayscale. Koordinat menggunakan indeks dari 0.

**Area gelap — baris 0, kolom 0**

```text
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0
```

Minimum = 0, maksimum = 0, rentang = **0**.

**Area terang — baris 688, kolom 456**

```text
255 255 255 255 255 255 255 255
255 255 255 255 255 255 255 255
255 255 255 255 255 255 255 255
255 255 255 255 255 255 255 255
255 255 255 255 255 255 255 255
255 255 255 255 255 255 255 255
255 255 255 255 255 255 255 255
255 255 255 255 255 255 255 255
```

Minimum = 255, maksimum = 255, rentang = **0**.

Kedua potongan memiliki rentang nol karena masing-masing homogen (hitam pekat dan putih jenuh). Namun, rata-rata intensitasnya berbeda sebesar 255. Ini menunjukkan bahwa rentang intensitas dalam satu blok mengukur variasi, bukan tingkat kecerahan rata-ratanya.

## 4. Ukuran data mentah dan rasio kompresi

**Diketahui:** tinggi 1080 piksel, lebar 1920 piksel, 3 channel, 8 bit per channel. Ukuran file JPEG asli = 434.202 byte.

**Ditanya:** ukuran data mentah dan rasio kompresi.

**Jawab:**

```text
Ukuran mentah = H × W × channel × byte/channel
              = 1080 × 1920 × 3 × (8/8)
              = 6.220.800 byte ≈ 5,93 MiB

Rasio kompresi = ukuran mentah / ukuran JPEG
               = 6.220.800 / 434.202
               = 14,33 : 1

Pengurangan ukuran = (1 − 434.202/6.220.800) × 100%
                   = 93,02%
```

Ukuran representasi piksel mentah sekitar 14,33 kali ukuran file JPEG asli. Perhitungan ini membandingkan ukuran piksel mentah tanpa metadata dengan ukuran file JPEG aktual.

## Hasil topik live coding lainnya

| Topik | Hasil |
|---|---|
| Transformasi intensitas dan ekualisasi | `output_messi/02_ti_eq.png`; uji tambahan versi kontras rendah: `output_messi/02_ti_eq_kontras_rendah.png` |
| Filter spasial | `output_messi/03_filter_spasial.png` |
| Model warna RGB, CMYK, HSI, HSV | `output_messi/04_model_warna.png` |
| Morfologi (threshold 128, kernel 5×5) | `output_messi/05_morphology.png` |

Uji numerik untuk kelima topik lulus. Video uji (zoom digital foto Messi, bukan rekaman pertandingan) berhasil diproses sebanyak 36 frame pada 12 fps, dan hasil tersimpan di `output_messi/01_video_demo.avi`. Untuk filter video nyata, jalankan `1-Intro.py --mode video --video 0` dengan webcam atau berikan file video sendiri. Pengujian webcam belum dilakukan.

