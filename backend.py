import hashlib
import sqlite3
from datetime import datetime
from pathlib import Path

# Lokasi database selalu mengikuti folder file backend.py.
BERKAS_DB = Path(__file__).with_name("vending.db")
# Format waktu yang dipakai saat menyimpan waktu transaksi.
FORMAT_WAKTU = "%d-%m-%Y %H:%M"


# ===== 1. KESALAHAN KHUSUS APLIKASI =====
# UI membaca kode dan data kesalahan ini untuk menentukan pesan yang ditampilkan.
class KesalahanMesin(Exception):
    # Menyimpan kode kesalahan dan informasi tambahan untuk UI.
    def __init__(self, code, **data):
        super().__init__(code)
        self.code = code
        self.data = data


# ===== 2. BASIS DATA: KONEKSI DAN PEMBUATAN TABEL =====
def buka_database():
    # Membuka database dan membuat hasil query bisa diakses memakai nama kolom.
    connection = sqlite3.connect(BERKAS_DB)
    connection.row_factory = sqlite3.Row
    return connection


def siapkan_database():
    # Membuat tabel jika belum ada, jadi aman dipanggil saat aplikasi mulai.
    connection = buka_database()
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                price INTEGER NOT NULL,
                stock INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                items TEXT NOT NULL,
                total INTEGER NOT NULL,
                paid INTEGER NOT NULL,
                change_amount INTEGER NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        connection.commit()
    finally:
        connection.close()


# ===== 3. FUNGSI BANTU BASIS DATA DAN LOGIN ADMIN =====
def buat_hash_sandi(password):
    # Mengubah password menjadi hash sebelum dibandingkan dengan data admin.
    return hashlib.sha256(("vending::" + password).encode("utf-8")).hexdigest()


def ambil_semua(sql, params=()):
    # Menjalankan query baca dan mengembalikan semua baris hasilnya.
    connection = buka_database()
    try:
        return connection.execute(sql, params).fetchall()
    finally:
        connection.close()


def jalankan_perubahan(sql, params=()):
    # Menjalankan query perubahan data (INSERT/UPDATE/DELETE), lalu menyimpan perubahan.
    connection = buka_database()
    try:
        connection.execute(sql, params)
        connection.commit()
    finally:
        connection.close()


def periksa_admin(username, password):
    # Memeriksa apakah username ada dan hash password cocok.
    admin = ambil_semua("SELECT * FROM admins WHERE username = ?", (username,))
    if not admin:
        return False
    return admin[0]["password_hash"] == buat_hash_sandi(password)


# ===== 4. CRUD PRODUK =====
# CRUD berarti tambah, baca, ubah, dan hapus data.
def ambil_produk():
    # Mengambil semua produk dan mengurutkannya berdasarkan kode.
    return ambil_semua("SELECT * FROM products ORDER BY code")


def ambil_produk_berdasarkan_id(product_id):
    # Mengambil satu produk berdasarkan ID; None jika tidak ditemukan.
    product = ambil_semua("SELECT * FROM products WHERE id = ?", (product_id,))
    return product[0] if product else None


def ambil_produk_berdasarkan_kode(code):
    # Mengambil satu produk berdasarkan kode yang dimasukkan pengguna.
    product = ambil_semua("SELECT * FROM products WHERE code = ?", (code,))
    return product[0] if product else None


def tambah_produk(code, name, price, stock):
    # Menambahkan produk baru ke katalog.
    jalankan_perubahan(
        "INSERT INTO products (code, name, price, stock) VALUES (?, ?, ?, ?)",
        (code, name, price, stock),
    )


def ubah_produk(product_id, code, name, price, stock):
    # Mengubah data produk yang ID-nya cocok.
    jalankan_perubahan(
        "UPDATE products SET code = ?, name = ?, price = ?, stock = ? WHERE id = ?",
        (code, name, price, stock, product_id),
    )


def hapus_produk(product_id):
    # Menghapus produk dari katalog berdasarkan ID.
    jalankan_perubahan("DELETE FROM products WHERE id = ?", (product_id,))


# ===== 5. PENGELOLAAN SALDO KAS MESIN =====
def ambil_saldo_mesin():
    # Membaca saldo kas mesin; jika belum ada, saldo dianggap nol.
    row = ambil_semua("SELECT value FROM settings WHERE key = 'cash'")
    return int(row[0]["value"]) if row else 0


def tambah_saldo_mesin(amount):
    # Menambahkan saldo kas, atau membuat nilai saldo jika belum tersimpan.
    jalankan_perubahan(
        "INSERT INTO settings (key, value) VALUES ('cash', ?)"
        " ON CONFLICT(key) DO UPDATE SET value = CAST(value AS INTEGER) + CAST(excluded.value AS INTEGER)",
        (str(amount),),
    )


def tarik_saldo_mesin(amount):
    # Validasi lalu mengurangi saldo kas untuk penarikan admin.
    if amount < 1:
        raise KesalahanMesin("nominal_tidak_valid")

    cash = ambil_saldo_mesin()
    if amount > cash:
        raise KesalahanMesin("saldo_tidak_cukup", cash=cash)

    jalankan_perubahan(
        "UPDATE settings SET value = CAST(value AS INTEGER) - ? WHERE key = 'cash'",
        (amount,),
    )
    return cash - amount


# ===== 6. RIWAYAT TRANSAKSI =====
def ambil_riwayat_transaksi():
    # Mengambil riwayat transaksi terbaru lebih dulu.
    return ambil_semua("SELECT * FROM transactions ORDER BY id DESC")


# ===== 7. KERANJANG DAN PERHITUNGAN TOTAL =====
def ambil_barang_keranjang(cart):
    # Mengubah isi keranjang (ID dan jumlah) menjadi data produk lengkap.
    items = []
    for product_id, quantity in cart.items():
        product = ambil_produk_berdasarkan_id(product_id)
        if product is not None:
            items.append((product, quantity))
    return items


def hitung_total(items):
    # Menjumlahkan harga semua barang di keranjang.
    return sum(product["price"] * quantity for product, quantity in items)


def tambah_ke_keranjang(cart, product, quantity):
    # Memeriksa jumlah dan stok sebelum menambahkan barang ke keranjang.
    if quantity < 1:
        raise KesalahanMesin("jumlah_tidak_valid")

    in_cart = cart.get(product["id"], 0)
    available = product["stock"] - in_cart
    if quantity > available:
        raise KesalahanMesin("stok_tidak_cukup", available=available, name=product["name"])

    cart[product["id"]] = in_cart + quantity
    return cart[product["id"]]


# ===== 8. PROSES PEMBELIAN DAN PEMBAYARAN =====
def simpan_pembelian(items, items_text, total, paid, change):
    # Menyimpan transaksi, mengurangi stok, dan menambah kas dalam satu transaksi DB.
    connection = buka_database()
    try:
        for product, quantity in items:
            connection.execute(
                "UPDATE products SET stock = stock - ? WHERE id = ?",
                (quantity, product["id"]),
            )
        connection.execute(
            "INSERT INTO transactions (items, total, paid, change_amount, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (items_text, total, paid, change, datetime.now().strftime(FORMAT_WAKTU)),
        )
        cash = int(
            connection.execute("SELECT value FROM settings WHERE key = 'cash'").fetchone()[0]
        )
        connection.execute(
            "UPDATE settings SET value = ? WHERE key = 'cash'", (str(cash + total),)
        )
        connection.commit()
    finally:
        connection.close()


def selesaikan_pembelian(cart, paid):
    # Memvalidasi pembelian dari keranjang sampai pembayaran siap disimpan.
    items = ambil_barang_keranjang(cart)
    if not items:
        raise KesalahanMesin("keranjang_kosong")

    total = hitung_total(items)
    if paid < total:
        raise KesalahanMesin("uang_kurang", missing=total - paid)

    change = paid - total
    if change > ambil_saldo_mesin():
        raise KesalahanMesin("uang_kembalian_tidak_cukup", change=change)

    for product, quantity in items:
        if product["stock"] < quantity:
            raise KesalahanMesin("stok_berubah", name=product["name"])

    items_text = ", ".join(
        f"{quantity}x {product['name']}" for product, quantity in items
    )
    simpan_pembelian(items, items_text, total, paid, change)
    return {
        "items": items_text,
        "total": total,
        "paid": paid,
        "change": change,
        "time": datetime.now().strftime(FORMAT_WAKTU),
    }
