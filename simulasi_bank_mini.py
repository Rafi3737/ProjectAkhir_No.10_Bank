from datetime import datetime

# ==================================================
# 1. PENYIMPANAN DATA
# ==================================================

nasabah = {}
rekening_terdaftar = set()

pegawai = {
    "admin01": {
        "nama": "Admin Bank",
        "pin": "1234"
    }
}

nomor_rekening = 1000000001
nomor_transaksi = 1

BIAYA_TRANSFER = 2500
BIAYA_TAGIHAN = 2500

jenis_tabungan = {
    "1": ("Tabungan Reguler", 50000),
    "2": ("Tabungan Pelajar", 10000)
}


# ==================================================
# 2. FUNCTION TAMBAHAN
# ==================================================

def garis():
    print("=" * 50)


def input_aman(pesan, wajib=True):
    """
    Membaca input dengan aman.
    Semua input wajib harus diisi; ENTER kosong akan menampilkan 'Harus diisi!'.
    """
    while True:
        try:
            jawaban = input(pesan)
        except (EOFError, KeyboardInterrupt):
            print("\nProgram dihentikan.")
            raise SystemExit(0)

        if not wajib or jawaban.strip():
            return jawaban

        print("Harus diisi! Input tidak boleh kosong.")


def jeda():
    # Jeda memang boleh dilanjutkan dengan menekan ENTER tanpa isi.
    input_aman("\nTekan ENTER untuk melanjutkan...", wajib=False)


def jalankan_dengan_jeda(fungsi, *args):
    hasil = fungsi(*args)
    jeda()
    return hasil


def rupiah(angka):
    return "Rp" + format(angka, ",").replace(",", ".")


def waktu_sekarang():
    return datetime.now().strftime("%d-%m-%Y %H:%M:%S")


def input_angka(pesan):
    for percobaan in range(5):
        try:
            angka = int(input_aman(pesan).strip())
            if angka > 0:
                return angka
            print("Angka harus lebih dari 0!")
        except ValueError:
            print("Input harus berupa angka!")

    print("Terlalu banyak input tidak valid. Program dihentikan.")
    raise SystemExit(1)


def input_teks(pesan):
    """Memastikan input teks tidak kosong, maksimal 5 percobaan."""
    for percobaan in range(5):
        teks = input_aman(pesan).strip()
        if teks:
            return teks
        print("Input tidak boleh kosong!")

    print("Terlalu banyak input kosong. Program dihentikan.")
    raise SystemExit(1)


def input_konfirmasi(pesan):
    """Menerima konfirmasi y/n, maksimal 5 percobaan."""
    for percobaan in range(5):
        jawaban = input_aman(pesan).strip().lower()
        if jawaban in ("y", "n"):
            return jawaban
        print("Masukkan y untuk ya atau n untuk tidak!")

    print("Terlalu banyak konfirmasi tidak valid. Program dihentikan.")
    raise SystemExit(1)


def nama_valid(nama):
    """Nama hanya boleh berisi huruf dan spasi."""
    return bool(nama) and all(
        karakter.isalpha() or karakter.isspace()
        for karakter in nama
    )


def input_pin(pesan):
    for percobaan in range(5):
        pin = input_aman(pesan).strip()
        if len(pin) == 4 and pin.isdigit():
            return pin
        print("PIN harus terdiri dari 4 angka!")

    print("Terlalu banyak PIN tidak valid. Program dihentikan.")
    raise SystemExit(1)


def buat_rekening():
    global nomor_rekening

    while str(nomor_rekening) in rekening_terdaftar:
        nomor_rekening += 1

    hasil = str(nomor_rekening)
    nomor_rekening += 1

    return hasil


def catat(data, jenis, nominal, biaya=0, keterangan="",
          id_transaksi=None, waktu=None):

    global nomor_transaksi

    if id_transaksi is None:
        id_transaksi = "TRX" + str(nomor_transaksi).zfill(6)
        nomor_transaksi += 1

    if waktu is None:
        waktu = waktu_sekarang()

    transaksi = (
        id_transaksi,
        waktu,
        jenis,
        nominal,
        biaya,
        data["saldo"],
        keterangan
    )

    data["riwayat"].append(transaksi)


def ambil_rekening(nomor):
    data = nasabah.get(nomor)

    if data is None:
        print("Rekening tidak ditemukan!")
        return None

    if data["status"] != "Aktif":
        print("Rekening tidak aktif!")
        return None

    return data


# ==================================================
# 3. REGISTRASI NASABAH
# ==================================================

def registrasi():
    garis()
    print("PEMBUKAAN REKENING")
    garis()

    nama = input_teks("Nama lengkap: ")

    if not nama_valid(nama):
        print("Nama tidak valid!")
        return

    print("\nJENIS TABUNGAN")
    print("1. Tabungan Reguler")
    print("2. Tabungan Pelajar")

    pilihan = input_aman("Pilih tabungan: ").strip()

    if pilihan not in jenis_tabungan:
        print("Pilihan tidak tersedia!")
        return

    nama_tabungan, setoran_awal = jenis_tabungan[pilihan]

    print("Setoran awal:", rupiah(setoran_awal))

    pin = input_pin("Buat PIN: ")
    konfirmasi = input_aman("Ulangi PIN: ").strip()

    if pin != konfirmasi:
        print("PIN tidak cocok!")
        return

    nomor = buat_rekening()

    nasabah[nomor] = {
        "nama": nama,
        "pin": pin,
        "jenis": nama_tabungan,
        "saldo_minimum": setoran_awal,
        "saldo": setoran_awal,
        "status": "Aktif",
        "riwayat": []
    }

    rekening_terdaftar.add(nomor)

    catat(
        nasabah[nomor],
        "Setoran Awal",
        setoran_awal,
        keterangan="Pembukaan rekening"
    )

    garis()
    print("PEMBUKAAN REKENING BERHASIL!")
    print("Nama           :", nama)
    print("Nomor rekening :", nomor)
    print("Jenis tabungan :", nama_tabungan)
    print("Saldo          :", rupiah(setoran_awal))


# ==================================================
# 4. LOGIN NASABAH
# ==================================================

def login_nasabah():
    garis()
    print("LOGIN NASABAH")
    garis()

    nomor = input_teks("Nomor rekening: ")
    data = nasabah.get(nomor)

    if data is None:
        print("Rekening tidak ditemukan!")
        return None

    if data["status"] != "Aktif":
        print("Rekening tidak aktif!")
        return None

    for percobaan in range(3):
        pin = input_aman("PIN: ").strip()

        if pin == data["pin"]:
            print("Login berhasil!")
            print("Selamat datang,", data["nama"])
            return nomor

        print("PIN salah! Sisa percobaan:", 2 - percobaan)

    print("Kesempatan login habis!")
    return None


# ==================================================
# 5. LOGIN PEGAWAI
# ==================================================

def login_pegawai():
    garis()
    print("LOGIN PEGAWAI")
    garis()

    username = input_teks("Username: ")
    data = pegawai.get(username)

    if data is None:
        print("Akun tidak ditemukan!")
        return None

    for percobaan in range(3):
        pin = input_aman("PIN: ").strip()

        if pin == data["pin"]:
            print("Login berhasil!")
            return username

        print("PIN salah! Sisa percobaan:", 2 - percobaan)

    print("Kesempatan login habis!")
    return None


# ==================================================
# 6. INFORMASI REKENING
# ==================================================

def informasi_rekening(nomor):
    data = ambil_rekening(nomor)

    if data is None:
        return

    garis()
    print("INFORMASI REKENING")
    garis()

    print("Nama           :", data["nama"])
    print("Nomor rekening :", nomor)
    print("Jenis tabungan :", data["jenis"])
    print("Status         :", data["status"])
    print("Saldo minimum  :", rupiah(data["saldo_minimum"]))
    print("Saldo          :", rupiah(data["saldo"]))


# ==================================================
# 7. SETOR TUNAI
# ==================================================

def setor_tunai(nomor):
    data = ambil_rekening(nomor)

    if data is None:
        return

    garis()
    print("SETOR TUNAI")
    garis()

    nominal = input_angka("Nominal setor: ")

    data["saldo"] += nominal

    catat(
        data,
        "Setor Tunai",
        nominal,
        keterangan="Setoran tunai"
    )

    print("\nSETOR TUNAI BERHASIL!")
    print("Nominal setor :", rupiah(nominal))
    print("Saldo sekarang:", rupiah(data["saldo"]))


# ==================================================
# 8. TARIK TUNAI
# ==================================================

def tarik_tunai(nomor):
    data = ambil_rekening(nomor)

    if data is None:
        return

    garis()
    print("TARIK TUNAI")
    garis()

    nominal = input_angka("Nominal tarik: ")

    if data["saldo"] - nominal < data["saldo_minimum"]:
        print("Saldo tidak mencukupi!")
        print("Saldo minimum:", rupiah(data["saldo_minimum"]))
        return

    data["saldo"] -= nominal

    catat(
        data,
        "Tarik Tunai",
        nominal,
        keterangan="Penarikan tunai"
    )

    print("\nPENARIKAN BERHASIL!")
    print("Nominal tarik :", rupiah(nominal))
    print("Saldo sekarang:", rupiah(data["saldo"]))


# ==================================================
# 9. TRANSFER ANTAR REKENING
# ==================================================

def transfer(nomor):
    global nomor_transaksi

    pengirim = ambil_rekening(nomor)

    if pengirim is None:
        return

    garis()
    print("TRANSFER ANTAR REKENING")
    garis()

    tujuan = input_teks("Nomor rekening tujuan: ")
    penerima = nasabah.get(tujuan)

    if penerima is None:
        print("Rekening tujuan tidak ditemukan!")
        return

    if tujuan == nomor:
        print("Tidak bisa transfer ke rekening sendiri!")
        return

    if penerima["status"] != "Aktif":
        print("Rekening penerima tidak aktif!")
        return

    print("Nama penerima:", penerima["nama"])

    nominal = input_angka("Nominal transfer: ")
    biaya = BIAYA_TRANSFER
    total = nominal + biaya

    if pengirim["saldo"] - total < pengirim["saldo_minimum"]:
        print("Saldo tidak mencukupi!")
        print("Total pembayaran:", rupiah(total))
        return

    konfirmasi = input_konfirmasi("Lanjutkan transfer? (y/n): ")

    if konfirmasi != "y":
        print("Transfer dibatalkan!")
        return

    pengirim["saldo"] -= total
    penerima["saldo"] += nominal

    id_trx = "TRX" + str(nomor_transaksi).zfill(6)
    nomor_transaksi += 1

    waktu = waktu_sekarang()

    catat(
        pengirim,
        "Transfer Keluar",
        nominal,
        biaya,
        "Ke rekening " + tujuan,
        id_trx,
        waktu
    )

    catat(
        penerima,
        "Transfer Masuk",
        nominal,
        0,
        "Dari rekening " + nomor,
        id_trx,
        waktu
    )

    print("\nTRANSFER BERHASIL!")
    print("ID transaksi:", id_trx)
    print("Nominal     :", rupiah(nominal))
    print("Biaya admin :", rupiah(biaya))
    print("Total       :", rupiah(total))
    print("Saldo       :", rupiah(pengirim["saldo"]))


# ==================================================
# 10. PEMBAYARAN TAGIHAN
# ==================================================

def pembayaran_tagihan(nomor):
    data = ambil_rekening(nomor)

    if data is None:
        return

    garis()
    print("PEMBAYARAN TAGIHAN")
    garis()

    tagihan = {
        "1": "Listrik",
        "2": "Air",
        "3": "Internet"
    }

    for kode, nama in tagihan.items():
        print(kode + ".", nama)

    pilihan = input_aman("Pilih tagihan: ").strip()

    if pilihan not in tagihan:
        print("Pilihan tidak tersedia!")
        return

    pelanggan = input_teks("Nomor pelanggan: ")

    nominal = input_angka("Jumlah tagihan: ")
    biaya = BIAYA_TAGIHAN
    total = nominal + biaya

    if data["saldo"] - total < data["saldo_minimum"]:
        print("Saldo tidak mencukupi!")
        return

    print("\nRINCIAN PEMBAYARAN")
    print("Jenis tagihan:", tagihan[pilihan])
    print("Nominal      :", rupiah(nominal))
    print("Biaya admin  :", rupiah(biaya))
    print("Total        :", rupiah(total))

    konfirmasi = input_konfirmasi("Konfirmasi pembayaran? (y/n): ")

    if konfirmasi != "y":
        print("Pembayaran dibatalkan!")
        return

    data["saldo"] -= total

    catat(
        data,
        "Pembayaran Tagihan",
        nominal,
        biaya,
        tagihan[pilihan] + " - " + pelanggan
    )

    print("\nPEMBAYARAN BERHASIL!")
    print("Saldo akhir:", rupiah(data["saldo"]))


# ==================================================
# 11. MUTASI REKENING
# ==================================================

def mutasi_rekening(nomor):
    data = ambil_rekening(nomor)

    if data is None:
        return

    garis()
    print("MUTASI REKENING")
    garis()

    if len(data["riwayat"]) == 0:
        print("Belum ada transaksi!")
        return

    for urutan, trx in enumerate(data["riwayat"], start=1):
        print("Transaksi ke-", urutan)
        print("ID transaksi:", trx[0])
        print("Waktu       :", trx[1])
        print("Jenis       :", trx[2])
        print("Nominal     :", rupiah(trx[3]))
        print("Biaya       :", rupiah(trx[4]))
        print("Saldo akhir :", rupiah(trx[5]))
        print("Keterangan  :", trx[6])
        garis()


# ==================================================
# 12. STATISTIK NASABAH
# ==================================================

def statistik_nasabah(nomor):
    data = ambil_rekening(nomor)

    if data is None:
        return

    pemasukan = 0
    pengeluaran = 0

    for trx in data["riwayat"]:
        jenis = trx[2]
        nominal = trx[3]
        biaya = trx[4]

        if jenis in (
            "Setoran Awal", "Setor Tunai", "Transfer Masuk"
        ):
            pemasukan += nominal

        elif jenis in (
            "Tarik Tunai", "Transfer Keluar",
            "Pembayaran Tagihan"
        ):
            pengeluaran += nominal + biaya

    garis()
    print("STATISTIK NASABAH")
    garis()

    print("Total pemasukan  :", rupiah(pemasukan))
    print("Total pengeluaran:", rupiah(pengeluaran))
    print("Jumlah transaksi :", len(data["riwayat"]))


# ==================================================
# 13. UPDATE PROFIL DAN PIN
# ==================================================

def update_profil(nomor):
    data = ambil_rekening(nomor)

    if data is None:
        return

    garis()
    print("PENGATURAN PROFIL")
    garis()

    print("1. Ubah nama")
    print("2. Ubah PIN")

    pilihan = input_aman("Pilih menu: ").strip()

    if pilihan == "1":
        nama = input_teks("Nama baru: ")

        if not nama_valid(nama):
            print("Nama tidak valid!")
            return

        data["nama"] = nama
        print("Nama berhasil diubah!")

    elif pilihan == "2":
        pin_lama = input_aman("PIN lama: ").strip()

        if pin_lama != data["pin"]:
            print("PIN lama salah!")
            return

        pin_baru = input_pin("PIN baru: ")

        if pin_baru == pin_lama:
            print("PIN baru harus berbeda!")
            return

        konfirmasi = input_aman("Ulangi PIN baru: ").strip()

        if pin_baru != konfirmasi:
            print("Konfirmasi tidak cocok!")
            return

        data["pin"] = pin_baru
        print("PIN berhasil diubah!")

    else:
        print("Pilihan tidak tersedia!")


# ==================================================
# 14. LIHAT NASABAH
# ==================================================

def lihat_nasabah():
    garis()
    print("DATA SELURUH NASABAH")
    garis()

    if len(nasabah) == 0:
        print("Belum ada nasabah!")
        return

    for urutan, nomor in enumerate(nasabah, start=1):
        data = nasabah[nomor]

        print("Nasabah ke-", urutan)
        print("Nama    :", data["nama"])
        print("Rekening:", nomor)
        print("Jenis   :", data["jenis"])
        print("Saldo   :", rupiah(data["saldo"]))
        print("Status  :", data["status"])
        garis()


# ==================================================
# 15. CARI NASABAH
# ==================================================

def cari_nasabah():
    nomor = input_teks("Nomor rekening: ")
    data = nasabah.get(nomor)

    if data is None:
        print("Nasabah tidak ditemukan!")
        return

    print("Nama    :", data["nama"])
    print("Rekening:", nomor)
    print("Jenis   :", data["jenis"])
    print("Saldo   :", rupiah(data["saldo"]))
    print("Status  :", data["status"])


# ==================================================
# 16. UPDATE NASABAH OLEH PEGAWAI
# ==================================================

def update_nasabah():
    nomor = input_teks("Nomor rekening: ")
    data = nasabah.get(nomor)

    if data is None:
        print("Nasabah tidak ditemukan!")
        return

    print("1. Ubah nama")
    print("2. Reset PIN")

    pilihan = input_aman("Pilih menu: ").strip()

    if pilihan == "1":
        nama = input_teks("Nama baru: ")

        if not nama_valid(nama):
            print("Nama tidak valid!")
            return

        data["nama"] = nama
        print("Nama berhasil diperbarui!")

    elif pilihan == "2":
        data["pin"] = input_pin("PIN baru: ")
        print("PIN berhasil direset!")

    else:
        print("Pilihan tidak tersedia!")


# ==================================================
# 17. UBAH STATUS REKENING
# ==================================================

def ubah_status_rekening():
    nomor = input_teks("Nomor rekening: ")
    data = nasabah.get(nomor)

    if data is None:
        print("Rekening tidak ditemukan!")
        return

    if data["status"] == "Ditutup":
        print("Rekening yang sudah ditutup tidak dapat diaktifkan!")
        return

    print("Status sekarang:", data["status"])
    print("1. Aktifkan")
    print("2. Nonaktifkan")

    pilihan = input_aman("Pilih tindakan: ").strip()

    if pilihan == "1":
        data["status"] = "Aktif"
        print("Rekening berhasil diaktifkan!")

    elif pilihan == "2":
        data["status"] = "Nonaktif"
        print("Rekening berhasil dinonaktifkan!")

    else:
        print("Pilihan tidak tersedia!")


# ==================================================
# 18. PENUTUPAN REKENING (SOFT DELETE: DATA DAN RIWAYAT TETAP DISIMPAN)
# ==================================================

def tutup_rekening():
    nomor = input_teks("Nomor rekening: ")
    data = nasabah.get(nomor)

    if data is None:
        print("Rekening tidak ditemukan!")
        return

    if data["status"] == "Ditutup":
        print("Rekening sudah ditutup!")
        return

    print("Nama :", data["nama"])
    print("Saldo:", rupiah(data["saldo"]))

    konfirmasi = input_konfirmasi("Tutup rekening? (y/n): ")

    if konfirmasi != "y":
        print("Penutupan dibatalkan!")
        return

    saldo_dikembalikan = data["saldo"]
    data["saldo"] = 0
    data["status"] = "Ditutup"

    catat(
        data,
        "Penutupan Rekening",
        saldo_dikembalikan,
        keterangan="Saldo dikembalikan kepada nasabah"
    )

    print("\nREKENING BERHASIL DITUTUP!")
    print("Saldo yang dikembalikan:", rupiah(saldo_dikembalikan))


# ==================================================
# 19. RIWAYAT NASABAH OLEH PEGAWAI
# ==================================================

def riwayat_nasabah_pegawai():
    nomor = input_teks("Nomor rekening: ")
    data = nasabah.get(nomor)

    if data is None:
        print("Nasabah tidak ditemukan!")
        return

    print("Nama:", data["nama"])

    if len(data["riwayat"]) == 0:
        print("Belum ada transaksi!")
        return

    for urutan, trx in enumerate(data["riwayat"], start=1):
        print("Transaksi ke-", urutan)
        print("ID        :", trx[0])
        print("Waktu     :", trx[1])
        print("Jenis     :", trx[2])
        print("Nominal   :", rupiah(trx[3]))
        print("Biaya     :", rupiah(trx[4]))
        print("Saldo     :", rupiah(trx[5]))
        print("Keterangan:", trx[6])
        garis()


# ==================================================
# 20. STATISTIK BANK
# ==================================================

def statistik_bank():
    aktif = 0
    nonaktif = 0
    ditutup = 0
    total_saldo = 0
    jumlah_transaksi = 0

    for nomor, data in nasabah.items():
        total_saldo += data["saldo"]
        jumlah_transaksi += len(data["riwayat"])

        if data["status"] == "Aktif":
            aktif += 1
        elif data["status"] == "Nonaktif":
            nonaktif += 1
        else:
            ditutup += 1

    garis()
    print("STATISTIK BANK")
    garis()

    print("Jumlah rekening:", len(nasabah))
    print("Rekening aktif :", aktif)
    print("Nonaktif       :", nonaktif)
    print("Ditutup        :", ditutup)
    print("Total saldo    :", rupiah(total_saldo))
    print("Total transaksi:", jumlah_transaksi)


# ==================================================
# 21. LAPORAN BANK
# ==================================================

def laporan_bank():
    total_setoran = 0
    total_penarikan = 0
    total_transfer = 0
    total_tagihan = 0
    total_biaya = 0

    for data in nasabah.values():
        for trx in data["riwayat"]:
            jenis = trx[2]
            nominal = trx[3]
            biaya = trx[4]

            total_biaya += biaya

            if jenis in ("Setoran Awal", "Setor Tunai"):
                total_setoran += nominal
            elif jenis == "Tarik Tunai":
                total_penarikan += nominal
            elif jenis == "Transfer Keluar":
                total_transfer += nominal
            elif jenis == "Pembayaran Tagihan":
                total_tagihan += nominal

    garis()
    print("LAPORAN TRANSAKSI BANK")
    garis()

    print("Total setoran   :", rupiah(total_setoran))
    print("Total penarikan :", rupiah(total_penarikan))
    print("Total transfer  :", rupiah(total_transfer))
    print("Total tagihan   :", rupiah(total_tagihan))
    print("Total biaya     :", rupiah(total_biaya))


# ==================================================
# 22. MENU NASABAH
# ==================================================

def menu_nasabah(nomor):
    while True:
        data = ambil_rekening(nomor)

        if data is None:
            break

        garis()
        print("MENU NASABAH")
        garis()

        print("Nama :", data["nama"])
        print("Saldo:", rupiah(data["saldo"]))

        print("1. Informasi rekening")
        print("2. Setor tunai")
        print("3. Tarik tunai")
        print("4. Transfer")
        print("5. Pembayaran tagihan")
        print("6. Mutasi rekening")
        print("7. Statistik transaksi")
        print("8. Ubah profil dan PIN")
        print("9. Logout")

        pilihan = input_aman("Pilih menu: ").strip()

        menu = {
            "1": informasi_rekening,
            "2": setor_tunai,
            "3": tarik_tunai,
            "4": transfer,
            "5": pembayaran_tagihan,
            "6": mutasi_rekening,
            "7": statistik_nasabah,
            "8": update_profil
        }

        if pilihan in menu:
            jalankan_dengan_jeda(menu[pilihan], nomor)

        elif pilihan == "9":
            print("Berhasil logout!")
            break

        else:
            print("Pilihan tidak tersedia!")
            jeda()


# ==================================================
# 23. MENU PEGAWAI
# ==================================================

def menu_pegawai(username):
    while True:
        garis()
        print("MENU PEGAWAI")
        garis()

        print("Pegawai:", pegawai[username]["nama"])

        print("1. Lihat semua nasabah")
        print("2. Cari nasabah")
        print("3. Registrasi nasabah")
        print("4. Update nasabah")
        print("5. Aktifkan/nonaktifkan rekening")
        print("6. Tutup rekening")
        print("7. Riwayat nasabah")
        print("8. Statistik bank")
        print("9. Laporan bank")
        print("10. Logout")

        pilihan = input_aman("Pilih menu: ").strip()

        menu = {
            "1": lihat_nasabah,
            "2": cari_nasabah,
            "3": registrasi,
            "4": update_nasabah,
            "5": ubah_status_rekening,
            "6": tutup_rekening,
            "7": riwayat_nasabah_pegawai,
            "8": statistik_bank,
            "9": laporan_bank
        }

        if pilihan in menu:
            jalankan_dengan_jeda(menu[pilihan])

        elif pilihan == "10":
            print("Berhasil logout!")
            break

        else:
            print("Pilihan tidak tersedia!")
            jeda()


# ==================================================
# 24. PROGRAM UTAMA
# ==================================================

def program_utama():
    while True:
        garis()
        print("BANK MINI SYSTEM")
        print("SIMULASI LAYANAN PERBANKAN")
        garis()

        print("1. Pembukaan rekening")
        print("2. Login nasabah")
        print("3. Login pegawai")
        print("4. Keluar")

        pilihan = input_aman("Pilih menu: ").strip()

        if pilihan == "1":
            jalankan_dengan_jeda(registrasi)

        elif pilihan == "2":
            nomor = jalankan_dengan_jeda(login_nasabah)

            if nomor is not None:
                menu_nasabah(nomor)

        elif pilihan == "3":
            username = jalankan_dengan_jeda(login_pegawai)

            if username is not None:
                menu_pegawai(username)

        elif pilihan == "4":
            print("Terima kasih telah menggunakan BANK MINI SYSTEM!")
            break

        else:
            print("Pilihan tidak tersedia!")
            jeda()


# ==================================================
# MENJALANKAN PROGRAM
# ==================================================

program_utama()