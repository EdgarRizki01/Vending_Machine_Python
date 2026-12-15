# Penjelasan Frontend Vending Machine

## Apa tugas frontend?

Frontend adalah bagian aplikasi yang berinteraksi langsung dengan pengguna. Pada proyek ini frontend dibuat dengan Tkinter dan berada di `frontend.py`.

Frontend menampilkan produk, tombol, keypad, formulir admin, dan pesan. Untuk membaca atau mengubah data, frontend memanggil fungsi di `backend.py`. Data tidak disimpan langsung oleh tampilan.

## Susunan utama file

### 1. Pengaturan tampilan

Bagian awal `frontend.py` berisi warna, jenis huruf, nama kolom tabel produk, dan nama kolom riwayat transaksi. Pengaturan ini dipakai bersama oleh berbagai layar agar tampilannya konsisten.

### 2. Fungsi pembantu tampilan

| Fungsi | Kegunaan |
| --- | --- |
| `ui_font()` dan `mono_font()` | Menentukan jenis dan ukuran huruf |
| `rupiah(amount)` | Mengubah angka menjadi format rupiah, misalnya `Rp 10.000` |
| `pick_fonts(root)` | Memilih jenis huruf yang tersedia di komputer |
| `make_card(parent)` | Membuat panel/kartu untuk mengelompokkan tampilan |
| `make_button(...)` | Membuat tombol dengan warna dan gaya yang konsisten |
| `build_topbar(...)` | Membuat bagian judul di atas layar |
| `build_table(...)` | Membuat tabel dengan scrollbar |
| `fill_product_table(...)` | Mengisi tabel produk dan memberi tanda stok rendah/kosong |
| `fill_history_table(...)` | Mengisi tabel riwayat transaksi |
| `show_dialog(...)`, `show_info(...)`, `ask_confirmation(...)` | Menampilkan pesan informasi atau meminta konfirmasi |

Fungsi pembantu ini mengurangi pengulangan kode saat membuat berbagai layar.

## Komponen layar

### `Keypad`

Membuat keypad angka untuk masukan kode produk, jumlah, dan nominal pembayaran. Tombol `*` digunakan untuk menghapus masukan, sedangkan `#` untuk mengonfirmasi.

### `PurchaseFrame` — layar pembelian

Layar ini menampilkan daftar produk, masukan kode/jumlah, dan keranjang belanja. Pengguna bisa memilih produk dari tabel atau memasukkan kodenya melalui keypad.

Alur pentingnya:

1. `press_digit()` menambahkan angka ke masukan.
2. `press_clear()` menghapus masukan.
3. `press_confirm()` meneruskan masukan sesuai tahap yang sedang aktif.
4. `submit_code()` mencari produk berdasarkan kode melalui backend.
5. `submit_quantity()` meminta backend memeriksa jumlah dan stok, lalu menambahkan produk ke keranjang.
6. `refresh_display()` dan `refresh_cart()` memperbarui tampilan setelah perubahan.
7. `open_payment()` membuka layar pembayaran setelah pengguna siap membayar.

### `PaymentFrame` — layar pembayaran

Menampilkan total belanja dan menerima nominal pembayaran melalui keypad atau tombol nominal yang tersedia.

- `process_payment()` meminta backend memproses transaksi.
- `handle_error()` menerjemahkan kesalahan backend menjadi pesan yang dapat dipahami pengguna, seperti uang kurang atau kas kembalian tidak cukup.
- Jika pembayaran berhasil, aplikasi beralih ke layar selesai.

### `FinishFrame` — ringkasan pembelian

Menampilkan ringkasan transaksi, termasuk barang, total belanja, uang dibayar, dan kembalian. Pengguna dapat memilih untuk membeli lagi atau keluar.

### `AdminLoginDialog` — login admin

Jendela pop-up untuk memasukkan username dan password. Fungsi `submit()` meminta backend memeriksa akun. Jika cocok, panel admin dibuka; jika tidak, pesan gagal ditampilkan.

### `AdminWindow` — panel admin

Panel admin menyediakan beberapa operasi:

- Tambah produk
- Ubah produk
- Hapus produk
- Lihat riwayat transaksi dan saldo
- Tambah atau tarik saldo kas mesin
- Logout

Fungsi `open_operation()` memilih bagian yang ditampilkan. Fungsi seperti `save_create()`, `save_update()`, dan `save_withdraw()` membaca masukan dari formulir, meminta backend melakukan perubahan, lalu memperbarui layar.

### `VendingApp` — jendela aplikasi utama

`VendingApp` adalah jendela Tkinter utama dan pengatur perpindahan layar.

- `switch_to()` mengganti layar yang sedang terlihat.
- `show_purchase()`, `show_payment()`, dan `show_finish()` memilih layar pembelian, pembayaran, atau ringkasan.
- `show_admin_login()` dan `show_admin()` membuka alur admin.
- `confirm_exit()` meminta konfirmasi sebelum aplikasi ditutup.

## Alur penggunaan aplikasi

```text
Layar Pembelian
      ↓ pilih produk dan jumlah
Keranjang
      ↓ lanjut bayar
Layar Pembayaran
      ↓ pembayaran berhasil
Ringkasan Transaksi
      ↓ beli lagi
Layar Pembelian
```

Alur admin dibuka dari tombol **Admin** pada layar pembelian: login → pilih operasi → isi atau lihat data → kembali ke menu admin atau logout.

## Hubungan frontend dengan backend

Frontend mengatur tampilan dan menerima tindakan pengguna. Backend memeriksa aturan serta mengelola database. Contohnya, ketika pengguna menambah produk ke keranjang, frontend mengambil masukan jumlah lalu memanggil backend untuk memeriksa stok. Hasilnya kemudian ditampilkan pada layar.

Program dimulai dari `vending_machine.py`. File itu menyiapkan database, membuat `VendingApp`, lalu menjalankan Tkinter dengan `mainloop()`.
