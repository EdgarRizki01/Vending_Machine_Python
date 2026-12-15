# Admin Tool

Skrip mandiri untuk menambahkan user admin ke database aplikasi vending machine.
Skrip ini **tidak** diimpor oleh aplikasi utama di folder `src/` dan tidak mengubah
kode aplikasi; ia hanya membuka file database SQLite secara langsung.

Jika file database belum ada (misalnya terhapus), skrip akan membuat file beserta
tabel-tabel yang dibutuhkan, lalu menambahkan user admin.

## Lokasi database

Secara default skrip memakai file database aplikasi:

```text
vending-machine/src/vending.db
```

Path ini dihitung dari lokasi `admin-tool/add_user.py` (`../src/vending.db`), sehingga
skrip tetap mengarah ke database yang benar meskipun dijalankan dari folder lain.
Path lain bisa ditentukan dengan opsi `--db`.

## Pemakaian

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

## Catatan

- Hanya memakai pustaka standar Python (`sqlite3`, `hashlib`, `argparse`, `getpass`).
- Format hash password sama dengan aplikasi: `SHA-256("vending::" + password)`.
- Jika `src/vending.db` belum ada, skrip membuat file dan seluruh tabel aplikasi
  (`admins`, `products`, `transactions`, `settings`) di folder `src/`.
- Saat database baru dibuat, tabel produk masih kosong; tambahkan produk lewat
  panel admin aplikasi setelah login.
