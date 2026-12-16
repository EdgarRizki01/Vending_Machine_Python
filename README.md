# Vending Machine

Aplikasi simulasi vending machine berbasis **Python + Tkinter** dengan penyimpanan **SQLite**.
Aplikasi mengikuti alur pada `flowchart algoritma.json` dan tampilan mengacu pada `image.png`
(keduanya berada di folder induk proyek). Tampilan awal langsung membuka layar pembelian.

## Fitur

- **Pembelian produk** lewat keypad angka atau klik langsung pada daftar produk.
- **Keranjang belanja** yang mendukung pembelian beberapa produk sekaligus.
- **Validasi stok** sebelum produk masuk keranjang dan sebelum transaksi disimpan.
- **Pembayaran** dengan validasi nominal, perhitungan kembalian, dan pengecekan saldo kas mesin.
- **Invoice pop-up**: total belanja sebagai angka utama, kembalian di bawahnya, dengan tombol
  **Beli Lagi** dan **Keluar**.
- **Login admin** lewat pop-up dengan pesan kegagalan.
- **Pengelolaan produk**: tambah, ubah, dan hapus produk.
- **Riwayat & saldo**: daftar transaksi tersimpan, saldo kas mesin saat ini, dan
  **total keuntungan kotor** dari seluruh transaksi.
- **Uang sisa**: melihat saldo kembalian mesin, menambah uang, dan tarik tunai lewat panel admin.
- Data produk, transaksi, akun admin, dan saldo kas disimpan di database SQLite.
- **Kelola user admin** lewat skrip mandiri `admin-tool/add_user.py`: user default,
  user custom, mode interaktif, dan ganti password.

## Menjalankan

Prasyarat: Python 3 dan modul `tkinter`. Tidak ada dependensi pihak ketiga.

```bash
cd vending-machine
python3 src/vending_machine.py
```

Jika `tkinter` belum tersedia di Linux:

```bash
sudo apt install python3-tk
```

Database `src/vending.db` disertakan bersama proyek dan sudah berisi produk contoh,
akun admin, serta saldo kas awal. Data produk hanya tersimpan di file SQLite tersebut,
tidak ditulis di dalam kode program. Jika file database dihapus, aplikasi tetap berjalan
dan membuat tabel kosong di `src/vending.db`; tambahkan user admin dengan
`admin-tool/add_user.py` sebelum login ke panel admin.

## Akun Admin

| Username | Password |
| -------- | -------- |
| admin    | admin123 |

Akun di atas sudah tersimpan di `src/vending.db` bawaan. Jika database dihapus atau
ingin menambah user admin lain, gunakan skrip mandiri di folder `admin-tool/`.

## Mengelola User Admin

Skrip `admin-tool/add_user.py` berdiri sendiri dan tidak diimpor oleh aplikasi utama.
Skrip ini langsung membuka `src/vending.db` dan membuat tabel database bila file belum ada.

Jalankan dari folder `vending-machine`:

```bash
python3 admin-tool/add_user.py
python3 admin-tool/add_user.py --username kasir --password rahasia123
python3 admin-tool/add_user.py --interactive
python3 admin-tool/add_user.py --replace
```

- Tanpa opsi, skrip menambahkan user default `admin` / `admin123`.
- `--username` dan `--password` membuat user custom.
- `--interactive` meminta username dan password lewat terminal.
- `--replace` mengganti password jika username sudah ada.
- `--db PATH` memakai database di lokasi lain.

Penjelasan lengkap ada di [`admin-tool/README.md`](admin-tool/README.md).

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
   Invoice tampil sebagai pop-up di atas tampilan utama yang sudah bersih untuk transaksi baru.
9. Pada pop-up invoice, pengguna memilih **Beli Lagi** (menutup pop-up) atau **Keluar**
   (dengan konfirmasi). Menutup pop-up lewat tombol X juga kembali ke tampilan utama.

### Alur admin

1. Tombol **Admin** membuka pop-up login di atas tampilan utama.
2. Admin memasukkan username dan password.
3. Jika login gagal, muncul pesan dan admin dapat mencoba lagi.
4. Jika login valid, panel admin tampil sebagai jendela pop-up. Admin memilih operasi:
   tambah produk, ubah produk, hapus produk, riwayat & saldo, atau uang sisa.
5. Saat menyimpan perubahan produk (tambah, ubah, hapus), muncul pop-up **Konfirmasi**
   berisi pertanyaan seperti "Apakah kamu akan mengubah produk ini?".
   - **Tidak** → perubahan dibatalkan.
   - **Ya** → data berubah, lalu tanda berhasil tampil langsung di panel admin selama
     5 detik (bukan pop-up).
6. Pada menu **Uang Sisa**, saldo kembalian mesin tampil beserta dua form:
   - **Tambah Uang Sisa** menambah saldo mesin.
   - **Tarik Tunai** mengurangi saldo mesin, dengan validasi nominal dan sisa saldo.
   Saldo dan pesan berhasil langsung diperbarui di tempat, pesan berhasil hilang
   otomatis setelah 5 detik.
7. Tombol **Logout** meminta konfirmasi "Apakah kamu benar-benar akan logout?";
   jika **Ya** panel admin ditutup dan kembali ke tampilan utama, jika **Tidak**
   tetap di panel admin.

## Struktur Database

| Tabel          | Isi                                                                 |
| -------------- | ------------------------------------------------------------------- |
| `products`     | `id`, `code`, `name`, `price`, `stock`                              |
| `transactions` | `id`, `items`, `total`, `paid`, `change_amount`, `created_at`       |
| `admins`       | `id`, `username`, `password_hash`                                   |
| `total_cash`  | `key`, `value` (menyimpan saldo kas mesin pada key `cash`)          |

Saldo kas awal adalah **Rp 200.000**. Setiap transaksi menambah saldo kas sebesar total belanja
(uang masuk dikurangi kembalian yang keluar).

Data awal (produk contoh, akun admin, saldo kas) sudah tersimpan langsung di dalam file
`src/vending.db`. Aplikasi hanya membuat tabel jika belum ada dan tidak menanam data awal apa pun
di kode, sehingga seluruh isi katalog dan saldo dikelola lewat database dan panel admin.

## Struktur Proyek

```
vending-machine/
├── src/
│   ├── vending_machine.py   # titik masuk aplikasi (main)
│   ├── backend.py           # database SQLite + logika pembelian (tanpa tkinter)
│   ├── admin_backend.py     # logika panel admin (tanpa tkinter)
│   ├── frontend.py          # seluruh tampilan Tkinter
│   └── vending.db           # database siap pakai (berisi produk, admin, saldo kas)
├── admin-tool/
│   ├── add_user.py          # skrip mandiri tambah/ganti user admin
│   ├── seed_products.py     # skrip mandiri isi data dummy produk
│   └── README.md            # panduan penggunaan admin-tool
├── README.md                # dokumentasi ini
└── PROGRESS.md              # catatan progres pengembangan
```

Pemisahan lapisan dan folder:

- `src/backend.py` menangani koneksi SQLite, pembacaan produk, keranjang, pembayaran,
  penyimpanan transaksi, pembacaan saldo kas, serta aturan bisnis pembelian (validasi stok,
  uang kurang, kecukupan kembalian). Modul ini tidak mengimpor `tkinter`.
- `src/admin_backend.py` menangani kebutuhan panel admin: login, tambah/ubah/hapus produk,
  riwayat transaksi, total keuntungan kotor, serta tambah/tarik saldo kas. Modul ini memakai
  helper koneksi dan `VendingError` dari `src/backend.py` agar path database tetap satu.
- `src/frontend.py` hanya menangani tampilan dan interaksi, lalu memanggil fungsi dari
  `src/backend.py` untuk alur pembelian dan `src/admin_backend.py` untuk panel admin.
  Kesalahan bisnis dikirim sebagai `VendingError` dengan kode seperti `underpaid` atau
  `insufficient_cash`, dan UI yang menerjemahkannya menjadi pesan.
- `src/vending_machine.py` menyiapkan database lalu menjalankan aplikasi. Jalankan dengan
  `python3 src/vending_machine.py` dari folder `vending-machine`.
- `admin-tool/add_user.py` adalah alat terpisah untuk menambah atau mengganti user admin
  di `src/vending.db`. Skrip ini tidak diimpor oleh aplikasi utama.

Seluruh penjelasan peran modul ditulis di README ini; file `.py` sengaja dibiarkan tanpa
komentar dan docstring agar kode tetap ringkas.

Untuk mengulang dari data awal, cadangkan file `src/vending.db` lebih dulu lalu salin kembali
saat ingin mereset isi database. Jika file itu dihapus, aplikasi tetap berjalan dengan
tabel kosong; buat ulang user admin lewat `admin-tool/add_user.py`, lalu tambahkan produk
lewat panel admin.

## Referensi Fungsi Backend

Backend aplikasi terbagi menjadi dua modul. Keduanya tidak mengimpor `tkinter` dan dapat
dipanggil langsung dari skrip Python lain, misalnya untuk pengujian.

- `src/backend.py`: koneksi database, pembacaan produk, keranjang, pembayaran, penyimpanan
  transaksi, dan pembacaan saldo kas.
- `src/admin_backend.py`: autentikasi admin, penulisan produk, riwayat, keuntungan kotor,
  serta tambah/tarik saldo kas. Modul ini mengimpor `VendingError`, `query_all`, `execute`,
  dan `get_machine_cash` dari `src/backend.py`.

### Konstanta dan kelas

| Nama | Modul | Keterangan |
| ---- | ----- | ---------- |
| `DB_FILE` | `backend.py` | Path file `src/vending.db` yang berada di folder yang sama dengan `src/backend.py`. Semua koneksi memakai path ini. |
| `TIME_FORMAT` | `backend.py` | Format waktu `%d-%m-%Y %H:%M` yang dipakai saat menyimpan transaksi dan saat menampilkan waktu di invoice. |
| `VendingError(code, **data)` | `backend.py` | Kelas exception untuk kesalahan aturan bisnis. `code` berisi jenis kesalahan, `data` berisi nilai pendukung (misalnya sisa stok atau saldo). UI menangkap exception ini lalu menyusun pesan untuk pengguna. |

Kode `VendingError` yang mungkin muncul:

| Kode | Modul | Muncul dari | Data | Arti |
| ---- | ----- | ----------- | ---- | ---- |
| `invalid_quantity` | `backend.py` | `add_to_cart` | — | Jumlah yang dimasukkan kurang dari 1. |
| `insufficient_stock` | `backend.py` | `add_to_cart` | `available`, `name` | Jumlah melebihi sisa stok yang bisa dibeli. |
| `invalid_amount` | `admin_backend.py` | `withdraw_machine_cash` | — | Nominal tarik tunai kurang dari 1. |
| `insufficient_balance` | `admin_backend.py` | `withdraw_machine_cash` | `cash` | Nominal tarik tunai melebihi saldo mesin. |
| `empty_cart` | `backend.py` | `finalize_purchase` | — | Keranjang kosong atau seluruh produknya sudah tidak ada. |
| `underpaid` | `backend.py` | `finalize_purchase` | `missing` | Uang yang dibayar kurang dari total belanja. |
| `insufficient_cash` | `backend.py` | `finalize_purchase` | `change` | Kembalian melebihi saldo kas mesin. |
| `stock_changed` | `backend.py` | `finalize_purchase` | `name` | Stok produk berubah dan tidak lagi mencukupi saat transaksi disimpan. |

## Referensi Fungsi `src/backend.py`

Modul ini berisi 13 fungsi untuk alur pembelian dan utilitas database bersama.

### 1. Koneksi dan utilitas database

**`open_db()`**
Membuka koneksi SQLite ke `DB_FILE` dengan `row_factory = sqlite3.Row`, sehingga hasil query
bisa diakses seperti dictionary (`row["name"]`). Pemanggil bertanggung jawab menutup koneksi.

**`init_database()`**
Membuat empat tabel bila belum ada: `admins`, `products`, `transactions`, dan `total_cash`,
lalu melakukan commit dan menutup koneksi. Fungsi ini tidak mengisi data awal apa pun; seluruh
data seed sudah berada di dalam file `src/vending.db`. Dipanggil sekali oleh
`src/vending_machine.py` sebelum aplikasi berjalan.

**`query_all(sql, params=())`**
Menjalankan query `SELECT` dengan parameter opsional dan mengembalikan seluruh baris hasil
sebagai list `sqlite3.Row`. Koneksi dibuka dan ditutup otomatis.

**`execute(sql, params=())`**
Menjalankan perintah `INSERT`, `UPDATE`, atau `DELETE`, lalu commit. Tidak mengembalikan nilai.
Koneksi selalu ditutup di blok `finally`, termasuk saat query gagal.

### 2. Produk (baca)

**`get_products()`**
Mengembalikan semua produk diurutkan berdasarkan `code`. Dipakai untuk mengisi tabel produk
di layar pembelian dan panel admin.

**`get_product_by_id(product_id)`**
Mengembalikan satu produk berdasarkan `id`, atau `None` bila tidak ditemukan. `id` adalah
primary key yang dipakai sebagai kunci keranjang dan baris tabel.

**`get_product_by_code(code)`**
Mengembalikan satu produk berdasarkan `code` (misalnya `"01"`), atau `None` bila tidak ada.
Dipakai saat pengguna mengetik kode lewat keypad dan saat admin memeriksa kode duplikat.

### 3. Saldo kas mesin (baca)

**`get_machine_cash()`**
Membaca nilai `cash` dari tabel `total_cash` dan mengembalikannya sebagai `int`.
Mengembalikan `0` bila baris tersebut belum ada.

### 4. Penyimpanan transaksi

**`save_purchase(items, items_text, total, paid, change)`**
Menyimpan satu transaksi dalam satu koneksi dan satu commit:

1. Mengurangi `stock` setiap produk pada `items` sebesar jumlah yang dibeli.
2. Menyisipkan baris baru ke `transactions` dengan waktu saat ini.
3. Menambah saldo `cash` sebesar `total` (uang masuk dikurangi kembalian yang keluar).

Parameter `items` berupa list pasangan `(produk, jumlah)`, `items_text` berupa ringkasan
teks untuk riwayat, dan `change` adalah kembalian yang disimpan sebagai `change_amount`.

### 5. Keranjang dan pembayaran

**`cart_items(cart)`**
Mengubah dictionary keranjang `{product_id: jumlah}` menjadi list pasangan
`(produk, jumlah)` dengan data produk terbaru dari database. Produk yang sudah dihapus
dilewati, sehingga keranjang tidak pernah berisi data produk yang tidak valid.

**`cart_total(items)`**
Menjumlahkan `price * quantity` dari seluruh item dan mengembalikan total belanja sebagai `int`.
Dipakai untuk menampilkan total keranjang dan total tagihan.

**`add_to_cart(cart, product, quantity)`**
Memvalidasi lalu menambahkan produk ke keranjang:

1. `quantity < 1` → `VendingError("invalid_quantity")`.
2. Sisa stok dihitung dari `product["stock"] - jumlah yang sudah ada di keranjang`.
   Jika permintaan melebihi sisa → `VendingError("insufficient_stock", available=..., name=...)`.
3. Bila valid, jumlah pada `cart` diperbarui dan total jumlah produk itu di keranjang
   dikembalikan.

**`finalize_purchase(cart, paid)`**
Memproses pembayaran dari awal sampai transaksi tersimpan. Urutan pemeriksaannya:

1. Keranjang kosong → `VendingError("empty_cart")`.
2. Hitung `total` dari `cart_total`.
3. `paid < total` → `VendingError("underpaid", missing=total - paid)`.
4. Hitung `change = paid - total`; jika melebihi saldo kas mesin →
   `VendingError("insufficient_cash", change=change)`.
5. Periksa ulang stok setiap produk; jika berubah →
   `VendingError("stock_changed", name=...)`.
6. Panggil `save_purchase` untuk mengurangi stok, menyimpan transaksi, dan menambah kas.

Jika berhasil, fungsi mengembalikan dictionary yang dipakai pop-up invoice:

```python
{
    "items": "2x Teh Botol, 1x Chitato",
    "total": 20000,
    "paid": 30000,
    "change": 10000,
    "time": "15-12-2026 15:46",
}
```

## Referensi Fungsi `src/admin_backend.py`

Modul ini berisi 9 fungsi untuk kebutuhan panel admin. Koneksi database, `VendingError`,
`query_all`, `execute`, dan `get_machine_cash` dipakai bersama melalui impor dari
`src/backend.py`.

### 1. Autentikasi admin

**`hash_password(password)`**
Mengembalikan hash SHA-256 dari `"vending::" + password` dalam bentuk hex. Dipakai saat
memeriksa login admin dan saat perlu membuat atau mengganti hash password di database.

**`check_admin(username, password)`**
Mencari admin berdasarkan username. Mengembalikan `False` bila username tidak ada, atau
membandingkan `password_hash` di database dengan `hash_password(password)`. Hasilnya `True`
hanya jika keduanya sama.

### 2. Produk (tulis)

**`create_product(code, name, price, stock)`**
Menambahkan produk baru ke tabel `products`. Kode produk wajib unik (dijaga oleh constraint
database); UI sudah memeriksa duplikat sebelum memanggil fungsi ini.

**`update_product(product_id, code, name, price, stock)`**
Mengubah keempat kolom produk (`code`, `name`, `price`, `stock`) untuk `id` tertentu.

**`delete_product(product_id)`**
Menghapus produk berdasarkan `id`. Produk yang sudah masuk keranjang akan otomatis diabaikan
oleh `cart_items` karena datanya tidak lagi ditemukan.

### 3. Saldo kas mesin (tulis)

**`add_machine_cash(amount)`**
Menambah saldo kas mesin sebesar `amount`. Memakai `INSERT ... ON CONFLICT` sehingga baris
`cash` otomatis dibuat jika belum ada, dan ditambahkan jika sudah ada. Tidak mengembalikan nilai.

**`withdraw_machine_cash(amount)`**
Menarik uang dari saldo mesin. Melempar `VendingError("invalid_amount")` bila `amount < 1`
dan `VendingError("insufficient_balance", cash=...)` bila nominal melebihi saldo. Jika valid,
saldo dikurangi dan saldo baru dikembalikan sebagai `int`.

### 4. Riwayat dan keuntungan

**`get_transactions()`**
Mengembalikan seluruh transaksi diurutkan dari yang terbaru (`ORDER BY id DESC`) untuk tabel
riwayat di panel admin.

**`get_gross_profit()`**
Menjumlahkan kolom `total` dari seluruh baris `transactions` dan mengembalikannya sebagai `int`.
Dipakai untuk menampilkan **total keuntungan kotor** di menu Riwayat & Saldo. Jika belum ada
transaksi, hasilnya `0`. Nilai ini berbeda dari saldo kas karena saldo kas dapat berubah
lewat tambah uang sisa atau tarik tunai admin.

### Urutan pemanggilan utama

```
frontend.AdminLoginDialog → admin_backend.check_admin
frontend.PurchaseFrame    → backend.get_products / get_product_by_code / get_product_by_id
                            backend.add_to_cart / cart_items / cart_total
frontend.PaymentFrame     → backend.finalize_purchase
backend.finalize_purchase → backend.cart_items → backend.cart_total
                            → backend.get_machine_cash → backend.save_purchase
frontend.AdminWindow      → admin_backend.get_transactions / get_gross_profit
                            admin_backend.create_product / update_product / delete_product
                            backend.get_products / get_product_by_id / get_product_by_code
                            backend.get_machine_cash
                            admin_backend.add_machine_cash / withdraw_machine_cash
```

## Catatan

- Password admin disimpan sebagai hash SHA-256 agar password asli tidak tersimpan di database.
- Aplikasi berjalan sebagai satu proses lokal, sehingga tidak ada penanganan akses bersamaan.
