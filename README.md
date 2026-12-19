# Tugas 1 PCV — Live Coding

**Pengolahan Citra dan Video (PCV)** · Python, NumPy, OpenCV, dan Matplotlib

Repository ini berisi lima program live coding pengolahan citra dan video, mulai dari pembacaan citra hingga operasi morfologi. Foto Lionel Messi digunakan sebagai citra utama agar hasil seluruh algoritma dapat dibandingkan pada objek yang sama.

## Daftar isi

- [Persiapan dan cara menjalankan](#persiapan-dan-cara-menjalankan)
- [Struktur repository](#struktur-repository)
- [01 — Introduction: citra dan video](#01--introduction-citra-dan-video)
- [02 — Transformasi intensitas dan ekualisasi](#02--transformasi-intensitas-dan-ekualisasi)
- [03 — Filter spasial](#03--filter-spasial)
- [04 — Model warna](#04--model-warna)
- [05 — Morfologi](#05--morfologi)
- [Tugas pekan ini](#tugas-pekan-ini)
- [Pengujian dan batasan](#pengujian-dan-batasan)

## Persiapan dan cara menjalankan

### 1. Clone repository

```bash
git clone https://github.com/dzakyhaady/Tugas-1-PCV-Live-Code.git
cd Tugas-1-PCV-Live-Code
```

### 2. Instal dependensi

Gunakan Python dengan virtual environment agar paket untuk proyek ini tidak mengganggu proyek lain.

**Windows PowerShell**

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
```

Jika perintah `python` membuka Microsoft Store, gunakan interpreter Python asli yang sudah terinstal, misalnya:

```powershell
& "$env:LOCALAPPDATA\Python\bin\python.exe" -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
```

**macOS/Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

| Package | Fungsi |
|---|---|
| NumPy | Representasi array, operasi piksel, perhitungan numerik |
| OpenCV | Pembacaan citra/video, penyimpanan, dan filter warna |
| Matplotlib | Visualisasi interaktif citra |

### 3. Jalankan seluruh program

Contoh Windows PowerShell menggunakan interpreter virtual environment:

```powershell
& $py 1-Intro.py
& $py 2-ti-eq.py
& $py 3-filter-spasial.py
& $py 4-model-warna.py
& $py 5-morphology.py
```

Untuk sistem yang memakai interpreter `python` pada terminal, ganti `& $py` menjadi `python`. Tambahkan `--no-show` untuk menjalankan tanpa membuka jendela visualisasi. Hasil tetap tersimpan sebagai file di folder [output_messi/](output_messi/). Jika Matplotlib belum terpasang, instal dari `requirements.txt` untuk mengaktifkan tampilan interaktif.

## Struktur repository

```text
Tugas-1-PCV-Live-Code/
├── 1-Intro.py                 # Read/show image, filter color image & video
├── 2-ti-eq.py                 # Transformasi intensitas dan hist. equalization
├── 3-filter-spasial.py         # Smoothing, sharpening, edge detection
├── 4-model-warna.py            # RGB, CMYK, HSI, HSV
├── 5-morphology.py             # Erosi, dilasi, opening, closing
├── pcv_utils.py                # Fungsi pendukung input/output dan display
├── make_photo_variants.py      # Variasi terang dan kontras rendah
├── make_demo_video.py          # Video uji dari foto asli
├── test_pcv.py                 # Uji numerik algoritma
├── requirements.txt            # Library yang diperlukan
├── assets/                     # Foto asli, variasi intensitas, dan video uji
├── output_messi/               # Semua hasil program
└── LAPORAN_TUGAS.md            # Perhitungan dan pembahasan tugas pekan ini
```

| No. | Materi | Source code | Hasil utama |
|---:|---|---|---|
| 01 | Introduction | [1-Intro.py](1-Intro.py) | [Citra](output_messi/01_intro.png) · [Video](output_messi/01_video_demo.avi) |
| 02 | Transformasi intensitas & ekualisasi | [2-ti-eq.py](2-ti-eq.py) | [Hasil](output_messi/02_ti_eq.png) |
| 03 | Filter spasial | [3-filter-spasial.py](3-filter-spasial.py) | [Hasil](output_messi/03_filter_spasial.png) |
| 04 | Model warna | [4-model-warna.py](4-model-warna.py) | [Hasil](output_messi/04_model_warna.png) |
| 05 | Morfologi | [5-morphology.py](5-morphology.py) | [Hasil](output_messi/05_morphology.png) |

## 01 — Introduction: citra dan video

### Tujuan

Memahami representasi citra digital, membaca dan menampilkan foto, melakukan segmentasi sederhana berdasarkan warna, serta menerapkan operasi yang sama pada setiap frame video.

**Source code:** [1-Intro.py](1-Intro.py)

```bash
python 1-Intro.py --color red
```

### A. Read dan show image

Citra utama memiliki tinggi 1080 piksel, lebar 1920 piksel, dan tiga channel warna. OpenCV membaca citra dengan urutan **BGR**, bukan RGB.

- `shape = (1080, 1920, 3)`
- `dtype = uint8`
- Nilai setiap channel berada pada rentang 0–255.

### B. Filter warna citra

Citra BGR dikonversi ke ruang warna HSV sehingga warna dapat dipilih berdasarkan hue, saturation, dan value. Program membuat binary mask dan mempertahankan hanya piksel pada rentang warna yang dipilih.

```text
BGR image → HSV image → inRange → binary mask → bitwise AND → hasil
```

| Pilihan | Rentang Hue OpenCV (0–179) |
|---|---|
| Red | 0–10 dan 170–179 |
| Green | 35–85 |
| Blue | 95–135 |
| Yellow | 18–35 |

Filter merah memakai dua interval karena hue merah melintasi batas lingkaran hue. Pada foto Messi, bagian bola, garis merah jersey, dan sebagian warna kulit masuk ke mask. Ini merupakan seleksi berdasarkan nilai warna, bukan identifikasi objek.

![Foto asli, variasi intensitas, mask dan filter warna merah](output_messi/01_intro.png)

*Hasil aktual: foto sumber dan variasi intensitas, mask biner, serta area yang lolos filter merah.*

### C. Filter warna video

Algoritma HSV yang sama diterapkan berulang pada setiap frame video. Frame asli dan hasil filter disusun berdampingan untuk memperlihatkan perubahannya.

```bash
python 1-Intro.py --mode video --video assets/messi_demo.avi --color red --video-output 01_video_demo.avi --no-show
```

![Frame asli di kiri dan hasil filter merah di kanan](output_messi/01_video_frame.png)

*Frame aktual hasil pengujian video. Kiri: input. Kanan: filter warna merah.*

| Parameter pengujian | Hasil |
|---|---|
| Input | 640 × 360 piksel |
| Output | 1280 × 360 piksel (asli dan hasil) |
| Frame rate | 12 fps |
| Frame diproses | 36 dari 36 |
| Durasi | 3 detik |

- [Video input: messi_demo.avi](assets/messi_demo.avi)
- [Video hasil filter: 01_video_demo.avi](output_messi/01_video_demo.avi)

Video uji dibuat dengan zoom digital dari foto Messi asli melalui [make_demo_video.py](make_demo_video.py); video tersebut **bukan rekaman pertandingan**.

Untuk mencoba kamera langsung gunakan:

```bash
python 1-Intro.py --mode video --video 0 --color red
```

Tekan **Q** untuk keluar. Input dapat diganti dengan video sendiri, misalnya `--video assets/video.mp4`.

## 02 — Transformasi intensitas dan ekualisasi

### Tujuan

Mengubah karakteristik intensitas piksel (brightness, contrast dan distribusi histogram) menggunakan persamaan matematis yang dihitung sendiri.

**Source code:** [2-ti-eq.py](2-ti-eq.py)

```bash
python 2-ti-eq.py
```

Konversi grayscale mengikuti pembobotan:

$$g = 0.299R+0.587G+0.114B$$

Dengan $r$ sebagai intensitas masukan dan $s$ sebagai keluaran:

| Transformasi | Persamaan | Fungsi |
|---|---|---|
| Negative | $s=255-r$ | Membalik intensitas terang dan gelap |
| Brightness | $s=\operatorname{clip}(r+b)$ | Menaikkan atau menurunkan kecerahan |
| Log | $s=255\frac{\ln(1+r)}{\ln(256)}$ | Memperjelas intensitas rendah |
| Gamma | $s=255(r/255)^\gamma$ | Mengubah kecerahan nonlinier |
| Threshold | $s=255$ jika $r\geq T$, selain itu $s=0$ | Menghasilkan citra biner |
| Contrast stretching | $s=255\frac{r-r_{min}}{r_{max}-r_{min}}$ | Memperluas rentang intensitas |

### Ekualisasi histogram manual

1. Hitung frekuensi masing-masing tingkat intensitas 0–255.
2. Hitung cumulative distribution function (CDF) melalui penjumlahan kumulatif frekuensi.
3. Tentukan CDF minimum bukan nol.
4. Petakan setiap intensitas menggunakan:

$$s_k=\operatorname{round}\left(255\frac{CDF(k)-CDF_{min}}{N-CDF_{min}}\right)$$

$N$ adalah jumlah piksel. Untuk citra konstan, program mengembalikan citra asli agar tidak terjadi pembagian dengan nol.

**Implementasi tidak menggunakan** fungsi siap pakai `cv2.equalizeHist()`, `cv2.LUT()`, `np.histogram()`, ataupun `np.cumsum()`. Histogram, CDF, dan tabel pemetaan intensitas dihitung di dalam program.

![Hasil negative, brightness, log, gamma, threshold, contrast stretching dan histogram equalization](output_messi/02_ti_eq.png)

Pada foto asli, transformasi gamma dan log memperjelas daerah gelap. Contrast stretching tidak mengubah rentang global karena foto asli sudah memiliki nilai 0 dan 255. Ekualisasi mengubah distribusi intensitas meskipun minimum dan maksimum tetap 0–255.

### Uji tambahan: citra kontras rendah

```bash
python 2-ti-eq.py --image assets/messi_kontras_rendah.png --output 02_ti_eq_kontras_rendah.png
```

![Hasil transformasi dan ekualisasi citra kontras rendah](output_messi/02_ti_eq_kontras_rendah.png)

| Kondisi grayscale | Minimum | Maksimum | Rentang |
|---|---:|---:|---:|
| Sebelum ekualisasi | 100 | 160 | 60 |
| Setelah ekualisasi | 0 | 255 | 255 |

Ekualisasi berhasil memanfaatkan rentang intensitas yang lebih luas. Histogram tidak harus menjadi seragam sempurna karena intensitas citra bersifat diskret.

## 03 — Filter spasial

### Tujuan

Melakukan operasi berdasarkan daerah tetangga di sekitar piksel menggunakan kernel. Contoh ini mencakup smoothing, sharpening, serta edge detection.

**Source code:** [3-filter-spasial.py](3-filter-spasial.py)

```bash
python 3-filter-spasial.py
```

Program menggunakan korelasi spasial dengan padding tepi dan penghitungan hasil berbobot secara langsung. Untuk smoothing, ditambahkan salt-and-pepper noise agar kemampuan reduksi noise dapat dibandingkan.

| Filter | Prinsip | Hasil pengamatan |
|---|---|---|
| Mean 3 × 3 | Rata-rata 9 piksel tetangga | Mengurangi noise sekaligus mengaburkan tepi |
| Gaussian 3 × 3 | Rata-rata berbobot, bobot terbesar di tengah | Penghalusan dengan pola bobot Gaussian |
| Median 3 × 3 | Urutkan nilai tetangga, pilih nilai tengah | Efektif untuk menghilangkan salt-and-pepper noise |
| Sharpening | Tekankan perbedaan nilai pusat dengan tetangga | Kontur dan detail menjadi lebih tajam |
| Laplacian | Turunan spasial orde kedua | Menonjolkan perubahan intensitas |
| Sobel | Gradien arah horizontal dan vertikal | Menampilkan kontur objek |

Mean kernel:

```text
1/9 × [1 1 1]
      [1 1 1]
      [1 1 1]
```

Gaussian kernel:

```text
1/16 × [1 2 1]
       [2 4 2]
       [1 2 1]
```

![Hasil filter spasial: original, noise, mean, Gaussian, median, sharpening, Laplacian, Sobel](output_messi/03_filter_spasial.png)

*Median menghasilkan citra yang lebih bersih pada contoh noise impuls; Sobel dan Laplacian menampilkan tepi bola, wajah, dan jersey.*

## 04 — Model warna

### Tujuan

Memahami representasi warna dan mengonversi RGB ke CMYK, HSI dan HSV, kemudian mengembalikan masing-masing model ke RGB.

**Source code:** [4-model-warna.py](4-model-warna.py)

```bash
python 4-model-warna.py
```

| Model | Komponen | Penjelasan |
|---|---|---|
| RGB | Red, Green, Blue | Model warna aditif untuk tampilan digital |
| CMYK | Cyan, Magenta, Yellow, Black | Representasi warna berbasis campuran tinta |
| HSI | Hue, Saturation, Intensity | Memisahkan warna dari rata-rata intensitas |
| HSV | Hue, Saturation, Value | Memisahkan warna dari komponen maksimum RGB |

Semua konversi dihitung manual dengan RGB yang dinormalisasi ke 0–1.

**RGB → CMYK**

$$K=1-\max(R,G,B),\qquad C=\frac{1-R-K}{1-K}$$

Magenta dan yellow mengikuti bentuk serupa. Untuk hitam murni ($K=1$), ketiga channel CMY ditangani terpisah.

**RGB → HSI**

$$I=\frac{R+G+B}{3}$$

$$S=1-\frac{3\min(R,G,B)}{R+G+B}$$

Hue diperoleh dari sudut hubungan komponen RGB; kasus piksel hitam ditangani agar tidak membagi dengan nol.

**RGB → HSV**

$$V=\max(R,G,B),\qquad S=\frac{\max(R,G,B)-\min(R,G,B)}{\max(R,G,B)}$$

Hue ditentukan berdasarkan channel dominan. Jika nilai maksimum nol, saturation ditetapkan nol.

![Channel RGB, CMYK, HSI, HSV, dan hasil rekonstruksi RGB](output_messi/04_model_warna.png)

Hasil konversi balik untuk CMYK, HSI, dan HSV memberikan galat maksimum yang tercetak sebagai 0,00000000 tingkat intensitas pada pengujian foto ini. Nilai tersebut menunjukkan konsistensi numerik konversi dalam presisi yang ditampilkan, bukan klaim akurasi terhadap profil warna perangkat cetak.

## 05 — Morfologi

### Tujuan

Menganalisis bentuk foreground dalam citra biner menggunakan structuring element. Program menggunakan threshold 128 dan kernel persegi 5 × 5 secara default.

**Source code:** [5-morphology.py](5-morphology.py)

```bash
python 5-morphology.py --threshold 128 --size 5
```

| Operasi | Definisi | Efek |
|---|---|---|
| Erosi | Minimum nilai piksel tetangga | Mengecilkan foreground dan menghilangkan bagian kecil |
| Dilasi | Maksimum nilai piksel tetangga | Memperbesar foreground dan menyambungkan bagian berdekatan |
| Opening | Erosi lalu dilasi | Menghapus objek putih kecil atau tonjolan |
| Closing | Dilasi lalu erosi | Menutup celah atau lubang kecil |

![Original grayscale, binary, erosion, dilation, opening dan closing](output_messi/05_morphology.png)

| Kondisi | Jumlah piksel foreground |
|---|---:|
| Binary original | 293.903 |
| Erosi | 230.440 |
| Dilasi | 372.441 |
| Opening | 271.254 |
| Closing | 313.240 |

Erosi mengurangi jumlah piksel foreground, sedangkan dilasi menambah jumlahnya. Opening dan closing memperbaiki struktur foreground menurut ukuran kernel.

## Tugas pekan ini

Dokumen lengkap: [LAPORAN_TUGAS.md](LAPORAN_TUGAS.md). Keluaran statistik mentah: [laporan_intro.txt](output_messi/laporan_intro.txt).

### 1. Membaca dan menampilkan citra

Foto asli dibaca dengan OpenCV, direpresentasikan sebagai array NumPy dan dapat ditampilkan menggunakan Matplotlib. Hasil PNG sudah ditampilkan pada bagian 01.

### 2. Statistik tiga citra

Foto asli memiliki rata-rata intensitas relatif rendah sehingga digunakan sebagai contoh citra gelap. Dua variasi untuk analisis dibuat dari foto yang sama: versi terang menggunakan gamma 0,35 dan offset 25, sedangkan versi kontras rendah menggunakan pemetaan intensitas ke 100–160.

| Citra | Shape | Dtype | Minimum | Maksimum | Rata-rata BGR |
|---|---|---|---:|---:|---:|
| Foto asli (gelap) | (1080, 1920, 3) | uint8 | 0 | 255 | 62,06 |
| Versi terang | (1080, 1920, 3) | uint8 | 25 | 255 | 155,22 |
| Versi kontras rendah | (1080, 1920, 3) | uint8 | 100 | 160 | 114,60 |

| Citra | Min grayscale | Max grayscale | Mean grayscale | Rentang |
|---|---:|---:|---:|---:|
| Asli | 0 | 255 | 59,70 | 255 |
| Terang | 25 | 255 | 152,28 | 230 |
| Kontras rendah | 100 | 160 | 114,05 | 60 |

Versi terang memiliki rata-rata paling tinggi, sedangkan versi kontras rendah memiliki rentang intensitas paling sempit.

**Catatan:** dua variasi tersebut merupakan turunan dari satu foto, bukan tiga pengambilan foto yang independen. Jika dosen mengharuskan tiga foto berbeda, ganti dua variasi dengan foto lain melalui opsi `--images`.

```bash
python make_photo_variants.py
python 1-Intro.py --images assets/lionel-messi-football-hd-wallpaper-uhdpaper.com-512@0@i.jpg assets/foto_terang.jpg assets/foto_kontras_rendah.jpg
```

Perintah pertama hanya diperlukan untuk membuat ulang variasi bawaan; perintah kedua adalah contoh untuk mengolah tiga file yang berbeda setelah foto tambahan tersedia.

### 3. Potongan 8 × 8 piksel

Program mencari blok 8 × 8 grayscale dengan rata-rata piksel terendah dan tertinggi pada foto asli, pada grid non-overlap.

| Area | Koordinat awal (baris, kolom) | Min | Max | Rentang |
|---|---|---:|---:|---:|
| Gelap | (0, 0) | 0 | 0 | 0 |
| Terang | (688, 456) | 255 | 255 | 0 |

<details>
<summary>Lihat nilai matriks 8 × 8 yang dicetak program</summary>

**Area gelap**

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

**Area terang**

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

</details>

Kedua blok memiliki rentang 0 karena homogen; area gelap bernilai 0 (hitam), sedangkan area terang bernilai 255 (putih jenuh). Rentang mengukur variasi dalam blok, bukan rata-rata kecerahannya.

### 4. Perhitungan rasio kompresi

**Diketahui:** foto asli beresolusi 1920 × 1080 piksel, 3 channel, 8 bit per channel. Ukuran file JPEG aktual 434.202 byte.

$$\text{Ukuran mentah}=H\times W\times C\times\frac{b}{8}$$

$$=1080\times1920\times3\times1=6.220.800\text{ byte}$$

$$\text{Rasio kompresi}=\frac{6.220.800}{434.202}=14{,}33:1$$

$$\text{Pengurangan ukuran}=\left(1-\frac{434.202}{6.220.800}\right)\times100\%=93{,}02\%$$

Dengan demikian, file JPEG asli berukuran sekitar 1/14,33 dari representasi piksel mentahnya.

## Pengujian dan batasan

Jalankan:

```bash
python test_pcv.py
```

Pengujian memeriksa mask warna, histogram dan ekualisasi, mean/median filter, round-trip model warna, serta operasi morfologi. Pada lingkungan pengujian, Python 3.14, NumPy 2.5.5, dan OpenCV 5.1.0 berhasil menjalankan lima skrip tanpa GUI. Video demonstrasi juga berhasil diproses seluruh 36 frame.

**Hal yang perlu dilengkapi sebelum pengumpulan, jika dipersyaratkan:**

- Tiga foto pengambilan independen (dua variasi intensitas saat ini berasal dari satu foto).
- Pengujian webcam nyata serta tampilan interaktif Matplotlib di lingkungan yang sudah memasang paket tersebut.
- Identitas nama/NRP pada [LAPORAN_TUGAS.md](LAPORAN_TUGAS.md).

### Aset

Foto asli: `lionel-messi-football-hd-wallpaper-uhdpaper.com-512@0@i.jpg` (file yang disediakan oleh mahasiswa; nama asal mengacu pada UHDpaper). Seluruh gambar hasil dalam folder output berasal dari pengolahan foto ini. Hak atas foto asli tidak diklaim oleh repository ini.

