# Admin Tool

Kumpulan skrip mandiri untuk mengelola database aplikasi vending machine.
Skrip-skrip ini **tidak** diimpor oleh aplikasi utama di folder `src/` dan tidak
mengubah kode aplikasi; semuanya hanya membuka file database SQLite secara langsung.

Jika file database belum ada (misalnya terhapus), skrip akan membuat file beserta
tabel-tabel yang dibutuhkan.

## Lokasi database

Secara default skrip memakai file database aplikasi:

```text
vending-machine/src/vending.db
```

Path ini dihitung dari lokasi `admin-tool/add_user.py` (`../src/vending.db`), sehingga
skrip tetap mengarah ke database yang benar meskipun dijalankan dari folder lain.
Path lain bisa ditentukan dengan opsi `--db`.

## Menambah User Admin

Jalankan dari folder `vending-machine`:

```bash
python3 admin-tool/add_user.py
```

Tanpa opsi, user default yang dibuat adalah:

- Username: `admin`
- Password: `admin123`

### User custom

```bash
python3 admin-tool/add_user.py --username kasir --password rahasia123
```

Atau mode interaktif (password tidak ditampilkan saat diketik):

```bash
python3 admin-tool/add_user.py --interactive
```

Tekan Enter saat diminta untuk memakai nilai default `admin` / `admin123`.

### Opsi lain

| Opsi | Keterangan |
| --- | --- |
| `-u`, `--username` | Username admin (default `admin`). |
| `-p`, `--password` | Password admin (default `admin123`). |
| `--db PATH` | Membuka database di path tertentu. |
| `--replace` | Mengganti password bila username sudah terdaftar. |
| `-i`, `--interactive` | Meminta username dan password lewat terminal. |

Jika username sudah ada dan `--replace` tidak dipakai, skrip hanya memberi tahu
dan tidak menimpa password yang tersimpan.

## Data Dummy Produk

Skrip `seed_products.py` mengisi tabel `products` dengan contoh data produk
(kode, nama, harga, stok). Skrip ini hanya menambah data produk; tabel admin,
transaksi, dan saldo kas tidak diisi.

```bash
python3 admin-tool/seed_products.py
```

Tanpa opsi, produk dengan kode yang sudah ada akan dilewati agar data lama tidak
tertimpa. Untuk memperbarui nama/harga/stok produk dengan kode yang sama:

```bash
python3 admin-tool/seed_products.py --replace
```

Gunakan database lain jika diperlukan:

```bash
python3 admin-tool/seed_products.py --db /path/ke/vending.db
```

## Catatan

- Hanya memakai pustaka standar Python (`sqlite3`, `hashlib`, `argparse`, `getpass`).
- Format hash password sama dengan aplikasi: `SHA-256("vending::" + password)`.
- Jika `src/vending.db` belum ada, skrip membuat file dan seluruh tabel aplikasi
  (`admins`, `products`, `transactions`, `total_cash`) di folder `src/`.
- Saat database baru dibuat, tabel produk masih kosong; tambahkan produk lewat
  panel admin aplikasi setelah login atau jalankan `seed_products.py`.
- `seed_products.py` tidak membuat akun admin dan tidak mengubah saldo kas.
