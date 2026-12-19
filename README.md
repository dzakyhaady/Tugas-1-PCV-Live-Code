# PCV — Repository Live Coding menggunakan foto Lionel Messi

Pengolahan Citra dan Video | Lima topik live code + tugas pekan ini.

## 1. Persiapan

Buka folder `PCV-Live-Code` di VS Code dan buka terminal PowerShell pada folder tersebut. Pada laptop ini, shortcut `python` mengarah ke Microsoft Store, tetapi interpreter Python sebenarnya tersedia:

```powershell
$py = 'C:\Users\dzaky\AppData\Local\Python\bin\python.exe'
& $py --version
& $py -m pip install -r requirements.txt
```

Untuk komputer lain dengan perintah `python` aktif, gunakan `python -m pip install -r requirements.txt`. Pilih interpreter Python yang sesuai melalui **Python: Select Interpreter** di VS Code.

## 2. Struktur file

```text
PCV-Live-Code/
  1-Intro.py
  2-ti-eq.py
  3-filter-spasial.py
  4-model-warna.py
  5-morphology.py
  pcv_utils.py
  make_photo_variants.py  # dua variasi intensitas dari foto yang sama
  test_pcv.py
  requirements.txt
  assets/                # foto Messi asli, versi terang dan kontras rendah
  output_messi/           # hasil aktual setiap skrip
  LAPORAN_TUGAS.md        # pembahasan empat poin slide
```

## 3. Jalankan program

Foto utama yang diberikan mahasiswa adalah `assets/lionel-messi-football-hd-wallpaper-uhdpaper.com-512@0@i.jpg`. Semua skrip citra menggunakannya secara default.

```powershell
& $py 1-Intro.py
& $py 2-ti-eq.py
& $py 3-filter-spasial.py
& $py 4-model-warna.py
& $py 5-morphology.py
& $py test_pcv.py
```

Jika Matplotlib belum tersedia, tambahkan `--no-show` pada masing-masing lima skrip untuk menjalankannya tanpa GUI. Hasil tetap tersimpan di `output_messi/`.

### Filter video / webcam

```powershell
& $py 1-Intro.py --mode video --video 0 --color red
```

Tekan **Q** untuk keluar. Pilihan warna adalah `red`, `blue`, `green`, dan `yellow`. Untuk video sendiri, gunakan `--video assets/nama_video.mp4`. Tidak ada video asli dari mahasiswa pada versi ini; webcam/video asli perlu diuji sendiri.

### Tiga citra pada tugas pekan ini

Versi gelap adalah foto asli, versi terang diperoleh dengan gamma 0,35 + offset 25, dan versi kontras rendah diperoleh dengan kompresi intensitas ke rentang 100–160. Keduanya merupakan hasil pengolahan foto Messi yang sama, bukan dua pengambilan foto berbeda.

Regenerasi variasi (jika diperlukan):

```powershell
& $py make_photo_variants.py
```

Jika dosen mengharuskan tiga foto yang berbeda secara independen, tambahkan foto terang dan kontras rendah yang berbeda kemudian gunakan argumen `--images`:

```powershell
& $py 1-Intro.py --images assets/lionel-messi-football-hd-wallpaper-uhdpaper.com-512@0@i.jpg assets/foto_terang.jpg assets/foto_kontras_rendah.jpg
```

Laporan statistik aktual selalu tersimpan di `output_messi/laporan_intro.txt`. Untuk membandingkan ekualisasi pada versi kontras rendah:

```powershell
& $py 2-ti-eq.py --image assets/messi_kontras_rendah.png --output 02_ti_eq_kontras_rendah.png
```

## 4. Pemahaman untuk live coding

| Skrip | Konsep dan cara menjelaskan |
|---|---|
| 1 | Citra = matriks H×W×channel. OpenCV membaca BGR. Konversi ke HSV, pilih range hue/saturasi/value, buat mask dan ambil piksel yang lolos. Video memakai operasi yang sama pada setiap frame. |
| 2 | Grayscale dihitung dari bobot RGB. Intensitas r dipetakan ke s. Histogram dihitung dengan loop; CDF = jumlah kumulatif frekuensi. Equalization menggunakan pemetaan s = round(255 (CDF(r)−CDFmin)/(N−CDFmin)). Tidak menggunakan fungsi jadi untuk transformasi/ekualisasi. |
| 3 | Filter spasial memanfaatkan tetangga. Mean merata, Gaussian memberi bobot lebih besar di tengah, median memilih nilai tengah, sharpening memperjelas tepi, Laplacian/Sobel mendeteksi perubahan intensitas. |
| 4 | RGB adalah cahaya aditif; CMYK model tinta; HSI memisahkan hue, saturation, intensity rata-rata; HSV memisahkan hue, saturation, value maksimum. Konversi manual dua arah. |
| 5 | Foreground = putih (255). Erosi mengecilkan objek; dilasi memperbesar; opening = erosi→dilasi; closing = dilasi→erosi. |

### Rumus inti

- Negative: `s=255-r`; brightness: `s=clip(r+b)`; log: `s=255 ln(1+r)/ln(256)`; gamma: `s=255(r/255)^gamma`; stretch: `s=255(r-rmin)/(rmax-rmin)`; threshold: `s=255 jika r>=T, jika tidak s=0`.
- Filter spasial: jumlah produk piksel tetangga dengan bobot kernel. Median: urutkan tetangga, pilih nilai tengah.
- CMYK: `K=1-max(R,G,B)`, `C=(1-R-K)/(1-K)` (M, Y analog); hitam murni ditangani terpisah. R,G,B dinormalisasi 0..1.
- HSI: `I=(R+G+B)/3`, `S=1-3 min(R,G,B)/(R+G+B)`; hue dari sudut antar komponen.
- HSV: `V=max(R,G,B)`, `S=(max-min)/max` untuk max>0; hue menentukan sektor warna.
- Erosi: minimum piksel dalam kernel; dilasi: maksimum piksel (kernel simetris).

## 5. Pengumpulan ke GitHub

Buat repository kosong milik sendiri di GitHub. Lalu:

```powershell
git init
git add .
git commit -m "Tugas PCV foto Messi"
git branch -M main
git remote add origin URL_REPOSITORY_GITHUB_ANDA
git push -u origin main
```

Ganti URL dengan URL repo pribadi. Versi ini berisi foto yang disediakan mahasiswa (dan hasil transformasinya), bukan aset sintetis demo lama. Pastikan Anda memiliki hak menggunakan foto jika repository akan dipublikasikan.

