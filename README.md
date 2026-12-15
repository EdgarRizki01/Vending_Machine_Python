# Vending Machine

Aplikasi simulasi vending machine berbasis **Python + Tkinter** dengan penyimpanan **SQLite**.
Aplikasi mengikuti alur pada `flowchart algoritma.json`; tampilan awal langsung membuka layar pembelian.
Tampilan mengacu pada `image.png`.

## Fitur

- **Pembelian produk** lewat keypad angka atau klik langsung pada daftar produk.
- **Keranjang belanja** yang mendukung pembelian beberapa produk sekaligus.
- **Validasi stok** sebelum produk masuk keranjang dan sebelum transaksi disimpan.
- **Pembayaran** dengan validasi nominal, perhitungan kembalian, dan pengecekan saldo kas mesin.
- **Login admin** lewat pop-up dengan pesan kegagalan.
- **Pengelolaan produk**: tambah, ubah, dan hapus produk.
- **Riwayat & saldo**: daftar transaksi tersimpan beserta saldo kas mesin saat ini.
- **Uang sisa**: melihat saldo kembalian mesin, menambah uang, dan tarik tunai lewat panel admin.
- Data produk, transaksi, akun admin, dan saldo kas disimpan di database SQLite.

## Menjalankan

Prasyarat: Python 3 dan modul `tkinter`. Tidak ada dependensi pihak ketiga.

```bash
cd vending-machine
python3 vending_machine.py
```

Jika `tkinter` belum tersedia di Linux:

```bash
sudo apt install python3-tk
```

Database `vending.db` disertakan bersama proyek dan sudah berisi 6 produk contoh,
akun admin, serta saldo kas awal. Data produk hanya tersimpan di file SQLite tersebut,
tidak ditulis di dalam kode program. Jika file database dihapus, aplikasi tetap berjalan
dengan tabel kosong dan produk dapat ditambahkan lewat panel admin.

## Akun Admin

| Username | Password |
| -------- | -------- |
| admin    | admin123 |

Akun default dibuat otomatis jika tabel admin masih kosong.

## Alur Aplikasi

### Tampilan utama

Saat aplikasi dibuka, data produk diambil dari database dan aplikasi langsung menampilkan
daftar produk beserta keypad. Saldo kas mesin tidak ditampilkan di tampilan utama.
Di bagian atas tersedia:

- **Admin** untuk membuka pop-up login admin.
- **Keluar** untuk menutup aplikasi, dengan dialog konfirmasi.

### Alur pembelian

1. Daftar produk dan keypad ditampilkan.
2. Pengguna memilih produk (klik atau ketik kode lalu `#`) dan memasukkan jumlah (`#`).
3. Stok dicek. Jika tidak cukup, muncul pesan dan pengguna memilih ulang.
4. Setelah produk masuk keranjang, pengguna dapat menambah produk lagi atau menekan
   **Bayar Sekarang** (setara jawaban "tidak" pada "tambah produk lagi?").
5. Total harga dihitung, lalu pengguna memasukkan nominal uang.
6. Jika uang kurang, nominal yang kurang ditampilkan dan pengguna mengulang input.
7. Jika uang cukup, saldo kas mesin dicek untuk memastikan kembalian tersedia.
   Bila tidak cukup, transaksi dibatalkan dan pengguna diminta memakai uang lebih kecil
   atau membeli lebih banyak.
8. Stok diperbarui, transaksi disimpan, saldo kas mesin diperbarui, lalu kembalian ditampilkan.
9. Pengguna memilih **Beli Lagi** atau **Keluar** (dengan konfirmasi).

### Alur admin

1. Tombol **Admin** membuka pop-up login di atas tampilan utama.
2. Admin memasukkan username dan password.
3. Jika login gagal, muncul pesan dan admin dapat mencoba lagi.
4. Jika login valid, panel admin tampil sebagai jendela pop-up. Admin memilih operasi:
   tambah produk, ubah produk, hapus produk, riwayat & saldo, atau uang sisa.
5. Setelah setiap operasi, aplikasi menanyakan apakah ingin melakukan operasi lagi.
   - **Ya** kembali ke menu admin.
   - **Tidak** logout.
6. Pada menu **Uang Sisa**, saldo kembalian mesin tampil beserta dua form:
   - **Tambah Uang Sisa** menambah saldo mesin.
   - **Tarik Tunai** mengurangi saldo mesin, dengan validasi nominal dan sisa saldo.
   Saldo langsung diperbarui di tempat setelah operasi berhasil.
7. Tombol **Logout** menutup panel admin dan kembali ke tampilan utama.

## Struktur Database

| Tabel          | Isi                                                                 |
| -------------- | ------------------------------------------------------------------- |
| `products`     | `id`, `code`, `name`, `price`, `stock`                              |
| `transactions` | `id`, `items`, `total`, `paid`, `change_amount`, `created_at`       |
| `admins`       | `id`, `username`, `password_hash`                                   |
| `settings`     | `key`, `value` (menyimpan saldo kas mesin pada key `cash`)          |

Saldo kas awal adalah **Rp 200.000**. Setiap transaksi menambah saldo kas sebesar total belanja
(uang masuk dikurangi kembalian yang keluar).

Data awal (6 produk contoh, akun admin, saldo kas) sudah tersimpan langsung di dalam file
`vending.db`. Aplikasi hanya membuat tabel jika belum ada dan tidak menanam data awal apa pun
di kode, sehingga seluruh isi katalog dan saldo dikelola lewat database dan panel admin.

## Struktur Proyek

```
vending-machine/
├── vending_machine.py   # titik masuk aplikasi (main)
├── backend.py           # database SQLite + logika bisnis (tanpa tkinter)
├── ui.py                # seluruh tampilan Tkinter
├── vending.db           # database siap pakai (berisi produk, admin, saldo kas)
└── README.md            # dokumentasi ini
```

Pemisahan lapisan:

- `backend.py` menangani koneksi SQLite, data produk, transaksi, saldo kas, serta aturan
  bisnis (validasi stok, uang kurang, kecukupan kembalian). Modul ini tidak mengimpor `tkinter`.
- `ui.py` hanya menangani tampilan dan interaksi, lalu memanggil fungsi dari `backend.py`.
  Kesalahan bisnis dikirim sebagai `VendingError` dengan kode seperti `underpaid` atau
  `insufficient_cash`, dan UI yang menerjemahkannya menjadi pesan.
- `vending_machine.py` menyiapkan database lalu menjalankan aplikasi.

Seluruh penjelasan peran modul ditulis di README ini; file `.py` sengaja dibiarkan tanpa
komentar dan docstring agar kode tetap ringkas.

Untuk mengulang dari data awal, cadangkan file `vending.db` lebih dulu lalu salin kembali
saat ingin mereset isi database. Jika file itu dihapus, aplikasi tetap berjalan dengan
tabel kosong dan produk harus ditambahkan lewat panel admin.

## Catatan

- Password admin disimpan sebagai hash SHA-256 agar password asli tidak tersimpan di database.
  Untuk penggunaan nyata, gunakan algoritma hashing khusus password seperti bcrypt atau argon2.
- Aplikasi berjalan sebagai satu proses lokal, sehingga tidak ada penanganan akses bersamaan.
