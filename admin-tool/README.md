# Admin Tool

Skrip mandiri untuk menambahkan user admin ke database aplikasi vending machine.
Skrip ini **tidak** diimpor oleh aplikasi utama dan tidak mengubah kode
`vending-machine/`; ia hanya membuka file database SQLite secara langsung.

Jika file database belum ada (misalnya terhapus), skrip akan membuat file beserta
tabel-tabel yang dibutuhkan, lalu menambahkan user admin.

## Lokasi database

Secara default skrip memakai:

```text
vending-machine/vending.db
```

Path lain bisa ditentukan dengan opsi `--db`.

## Pemakaian

Jalankan dari folder mana saja:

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
- Saat database baru dibuat, tabel produk masih kosong; tambahkan produk lewat
  panel admin aplikasi.
