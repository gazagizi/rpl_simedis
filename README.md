# SIMEDIS - Sistem Rekam Medis Rumah Sakit

| | |
|---|---|
| Nama | Ghaza Atnandha Devgan |
| NIM | G.231.24.0115 |
| Kelas | RPL A1 |
| Tema | Sistem Rekam Medis Rumah Sakit |
| Judul Website | SIMEDIS (RS Sehat Sentosa) |
| Repository | https://github.com/gazagizi/rpl_simedis |
| Video Demonstrasi | [Google Drive](https://drive.google.com/drive/folders/1tQaL34o-JDtBdP6ph2ftlE-wxLsM1fPM?usp=sharing) |

SIMEDIS adalah website rekam medis rawat jalan untuk rumah sakit. Petugas pendaftaran mencatat data pasien dan mendaftarkan kunjungan ke poli, kemudian dokter mengisi rekam medis pasien dengan format SOAP (Subjective, Objective, Assessment, Plan). Riwayat berobat setiap pasien tersimpan dan bisa dilihat kembali atau dicetak.

## Fitur

**Login dan hak akses**
- Login dan logout untuk dua peran: Admin (petugas) dan Dokter.
- Semua halaman wajib login. Menu dan aksi menyesuaikan peran.

**Dashboard**
- Jumlah pasien, kunjungan hari ini, kunjungan yang belum selesai, dan yang sudah selesai.
- Daftar kunjungan terbaru. Dokter hanya melihat data miliknya.

**Data Pasien (CRUD)**
- Tambah, lihat, ubah, hapus pasien.
- No. Rekam Medis dibuat otomatis (contoh `RM-000001`).
- NIK wajib 16 digit dan tidak boleh ganda.
- Pencarian berdasarkan nama, No. RM, atau NIK.
- Halaman detail berisi riwayat kunjungan dan rekam medis pasien.

**Pendaftaran Kunjungan (CRUD)**
- Admin mendaftarkan pasien ke poli dan dokter pada tanggal tertentu.
- Dokter yang dipilih harus bertugas di poli yang dipilih.
- Status kunjungan: Menunggu, Diperiksa, Selesai, Batal.
- Filter berdasarkan tanggal dan status.

**Rekam Medis (SOAP)**
- Dokter mengisi keluhan, tanda vital (tensi, suhu, nadi, berat badan), hasil pemeriksaan, diagnosa, tindakan, resep, dan catatan.
- Saat mengisi, dokter bisa melihat riwayat rekam medis pasien sebelumnya.
- Rekam medis hanya bisa diisi oleh dokter yang menangani kunjungan tersebut.
- Lembar rekam medis bisa dicetak.

**Data Dokter dan Poli (CRUD)**
- Admin mengelola data poli dan dokter. Setiap dokter otomatis dibuatkan akun login.
- Data yang masih dipakai (misalnya pasien yang sudah punya kunjungan) tidak bisa dihapus.

## Teknologi

- Python 3.12
- Django 5.2
- SQLite
- HTML, CSS, dan JavaScript (tanpa framework CSS)

## Struktur Project

```
simedis/      pengaturan project dan url utama
accounts/     login dan logout, pengecekan peran
master/       data poli dan dokter
pasien/       data pasien
pelayanan/    dashboard, kunjungan, rekam medis, data demo
templates/    template dasar (base.html) dan halaman konfirmasi hapus
static/       css dan js
screenshots/  tangkapan layar website
```

## Cara Menjalankan

1. Clone repository lalu masuk ke foldernya.
   ```
   git clone https://github.com/gazagizi/rpl_simedis.git
   cd rpl_simedis
   ```
2. Buat dan aktifkan virtual environment.
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install library.
   ```
   pip install -r requirements.txt
   ```
4. Buat database.
   ```
   python manage.py migrate
   ```
5. Isi data contoh (opsional, tapi disarankan untuk mencoba).
   ```
   python manage.py seed_demo
   ```
6. Jalankan server, lalu buka `http://127.0.0.1:8000/`.
   ```
   python manage.py runserver
   ```

## Akun Uji Coba

Akun berikut dibuat oleh perintah `seed_demo`. Semua data pasien di dalamnya fiktif.

| Peran | Username | Password |
|---|---|---|
| Admin | admin | admin123 |
| Dokter Poli Umum | dr.andi | dokter123 |
| Dokter Poli Umum | dr.sinta | dokter123 |
| Dokter Poli Gigi | drg.budi | dokter123 |
| Dokter Poli Anak | dr.rina | dokter123 |

## Pengujian

### Pengujian otomatis

Pengujian memakai `TestCase` bawaan Django (20 test pada `accounts/tests.py`, `pasien/tests.py`, dan `pelayanan/tests.py`).

```
python manage.py test
```

Hasil: `Ran 20 tests ... OK`

### Pengujian manual (black box)

| No | Skenario | Hasil yang diharapkan | Hasil |
|---|---|---|---|
| 1 | Login dengan username dan password benar | Masuk ke dashboard | Sesuai |
| 2 | Login dengan password salah | Muncul pesan "Username atau password salah!" | Sesuai |
| 3 | Membuka halaman tanpa login | Diarahkan ke halaman login | Sesuai |
| 4 | Tambah pasien baru | Pasien tersimpan dengan No. RM otomatis | Sesuai |
| 5 | Tambah pasien dengan NIK kurang dari 16 digit atau NIK yang sudah ada | Data ditolak dan muncul pesan | Sesuai |
| 6 | Ubah dan hapus pasien | Data berubah atau terhapus | Sesuai |
| 7 | Hapus pasien yang sudah punya kunjungan | Ditolak dengan pesan | Sesuai |
| 8 | Daftarkan kunjungan dengan dokter dari poli lain | Ditolak dengan pesan | Sesuai |
| 9 | Dokter membuka kunjungan lalu mengisi rekam medis | Status menjadi Diperiksa, lalu Selesai setelah disimpan | Sesuai |
| 10 | Dokter lain mencoba mengisi rekam medis yang bukan pasiennya | Ditolak | Sesuai |
| 11 | Dokter membuka menu admin (data dokter, poli, tambah pasien) | Ditolak, kembali ke dashboard | Sesuai |
| 12 | Melihat riwayat pasien | Semua kunjungan dan diagnosa tampil | Sesuai |
| 13 | Logout | Kembali ke halaman login | Sesuai |

## Screenshot

| Halaman | |
|---|---|
| Login | ![Login](screenshots/01-login.png) |
| Dashboard | ![Dashboard](screenshots/02-dashboard.png) |
| Data Pasien | ![Data Pasien](screenshots/03-pasien.png) |
| Detail dan Riwayat Pasien | ![Detail Pasien](screenshots/04-detail-pasien.png) |
| Kunjungan | ![Kunjungan](screenshots/05-kunjungan.png) |
| Pemeriksaan (SOAP) | ![Pemeriksaan](screenshots/06-periksa.png) |
| Lembar Rekam Medis | ![Rekam Medis](screenshots/07-rekam-medis.png) |
| Data Dokter | ![Data Dokter](screenshots/08-dokter.png) |
