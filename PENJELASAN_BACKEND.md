# Penjelasan Backend Vending Machine

## Apa tugas backend?

Backend adalah bagian program yang mengurus data dan aturan utama vending machine. Backend membaca dan mengubah data di `vending.db`, memeriksa stok serta pembayaran, dan memberi hasil atau kesalahan kepada tampilan.

File `backend.py` tidak mengurus tampilan Tkinter. File `ui.py` memanggil fungsi backend, lalu menampilkan hasilnya kepada pengguna.

## Bagian-bagian backend

### 1. Pengaturan dan kesalahan aplikasi

- `BERKAS_DB` menunjuk ke file database `vending.db` yang berada di folder yang sama dengan `backend.py`.
- `FORMAT_WAKTU` menentukan format tanggal dan waktu transaksi.
- `KesalahanMesin` adalah jenis kesalahan khusus aplikasi. Backend mengirim kode kesalahan dan informasi tambahan lewat objek ini agar UI dapat menampilkan pesan yang sesuai.

Contoh: saat pembayaran kurang, backend mengirim kode `uang_kurang` beserta jumlah kekurangannya.

### 2. Koneksi dan pembuatan tabel

- `buka_database()` membuka koneksi SQLite. Hasil query dapat diakses memakai nama kolom, seperti `produk["price"]`.
- `siapkan_database()` membuat tabel jika tabel tersebut belum tersedia. Fungsi ini dipanggil saat aplikasi mulai.

Tabel yang digunakan:

| Tabel | Data yang disimpan |
| --- | --- |
| `admins` | Nama pengguna admin dan hash kata sandi |
| `products` | Kode, nama, harga, dan stok produk |
| `transactions` | Barang yang dibeli, total, uang dibayar, kembalian, dan waktu transaksi |
| `settings` | Pengaturan aplikasi, termasuk saldo kas dengan key `cash` |

Nama tabel dan kolom tetap dalam bahasa Inggris karena sudah menjadi struktur database yang digunakan aplikasi.

### 3. Fungsi bantu database dan login admin

- `buat_hash_sandi(password)` menghasilkan hash SHA-256 dari kata sandi.
- `ambil_semua(sql, params=())` menjalankan query untuk membaca data dan mengembalikan semua baris hasilnya.
- `jalankan_perubahan(sql, params=())` menjalankan perintah yang mengubah data, lalu menyimpan perubahan dengan `commit()`.
- `periksa_admin(username, password)` mencari akun berdasarkan nama pengguna dan membandingkan hash kata sandi.

Fungsi query memakai tanda `?` dan parameter terpisah untuk memasukkan nilai, misalnya nama pengguna, ke perintah SQL.

### 4. CRUD produk

CRUD adalah singkatan dari tambah, baca, ubah, dan hapus data.

| Fungsi | Kegunaan |
| --- | --- |
| `tambah_produk(...)` | Menambahkan produk baru |
| `ambil_produk()` | Mengambil semua produk dan mengurutkannya berdasarkan kode |
| `ambil_produk_berdasarkan_id(id)` | Mengambil satu produk berdasarkan ID |
| `ambil_produk_berdasarkan_kode(kode)` | Mengambil satu produk berdasarkan kode |
| `ubah_produk(...)` | Mengubah data produk berdasarkan ID |
| `hapus_produk(id)` | Menghapus produk berdasarkan ID |

### 5. Pengelolaan saldo kas mesin

- `ambil_saldo_mesin()` membaca saldo kas. Jika nilai saldo belum ada, hasilnya dianggap nol.
- `tambah_saldo_mesin(nominal)` menambahkan uang ke saldo kas. Jika pengaturan saldo belum ada, fungsi membuatnya.
- `tarik_saldo_mesin(nominal)` memeriksa nominal dan saldo sebelum mengurangi uang. Nominal di bawah satu atau saldo yang tidak cukup menghasilkan `KesalahanMesin`.

### 6. Riwayat transaksi

`ambil_riwayat_transaksi()` mengambil transaksi dan mengurutkannya dari yang terbaru ke yang terlama.

### 7. Keranjang

- `ambil_barang_keranjang(keranjang)` mengubah daftar ID produk dan jumlah menjadi data produk lengkap.
- `hitung_total(barang)` menjumlahkan harga setiap produk dikalikan jumlahnya.
- `tambah_ke_keranjang(keranjang, produk, jumlah)` memeriksa jumlah dan stok. Barang hanya ditambahkan jika stoknya cukup, termasuk jumlah yang sudah berada di keranjang.

### 8. Pembelian dan pembayaran

`selesaikan_pembelian(keranjang, uang_dibayar)` mengatur alur pembayaran:

1. Mengambil data produk dari keranjang dan memastikan keranjang tidak kosong.
2. Menghitung total harga.
3. Memastikan uang yang dibayar cukup.
4. Menghitung kembalian dan memastikan kas mesin cukup untuk membayarnya.
5. Memastikan stok masih tersedia.
6. Memanggil `simpan_pembelian(...)` untuk menyimpan hasil transaksi.
7. Mengembalikan ringkasan barang, total, uang dibayar, kembalian, dan waktu.

`simpan_pembelian(...)` mengurangi stok produk, mencatat transaksi, dan menambah saldo kas sebesar total belanja. Perubahan tersebut disimpan bersama dalam satu koneksi database.

## Kode kesalahan

Backend menggunakan kode kesalahan agar UI tahu apa yang terjadi. Beberapa contohnya:

| Kode | Arti |
| --- | --- |
| `keranjang_kosong` | Tidak ada barang yang akan dibeli |
| `jumlah_tidak_valid` | Jumlah barang kurang dari satu |
| `stok_tidak_cukup` | Stok tidak cukup untuk jumlah yang diminta |
| `uang_kurang` | Uang yang dibayar lebih kecil dari total belanja |
| `uang_kembalian_tidak_cukup` | Kas mesin tidak cukup untuk memberikan kembalian |
| `stok_berubah` | Stok berubah sebelum transaksi disimpan |
| `nominal_tidak_valid` | Nominal penarikan tidak valid |
| `saldo_tidak_cukup` | Saldo kas tidak cukup untuk ditarik |

UI menangkap `KesalahanMesin`, membaca kodenya, lalu menampilkan pesan kepada pengguna.

## Ringkasan alur antarfile

1. `vending_machine.py` memanggil `siapkan_database()` saat aplikasi dimulai.
2. `ui.py` menampilkan layar dan menerima tindakan pengguna.
3. Saat perlu membaca atau mengubah data, UI memanggil fungsi dari `backend.py`.
4. Backend berinteraksi dengan `vending.db`, lalu mengembalikan hasil atau kode kesalahan.
5. UI menampilkan hasilnya.
