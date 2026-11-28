# ============================================================
#  BANK MINI SYSTEM
#  Simulasi Pelayanan Bank
#  Project Akhir Algoritma & Pemrograman (Modul 1 - 7)
#
#  Akun pegawai awal:
#    admin01  / admin123   (Kepala Cabang / Admin)
#    teller01 / teller123  (Teller)
#    cs01     / cs12345    (Customer Service)
#  Nasabah tidak ada data tetap, daftar lewat menu Registrasi.
# ============================================================

# ---------- DATA & KONSTANTA ----------
BANK_LAIN = ("BCA", "Mandiri", "BRI", "BNI", "BSI", "CIMB Niaga")   # tuple
JABATAN = ("TELLER", "CS", "ADMIN")                                 # tuple

# Tuple data pegawai awal: (id, nama, password, jabatan)
DATA_PEGAWAI_AWAL = (
    ("admin01", "Hendra Gunawan", "admin123", "ADMIN"),
    ("teller01", "Rina Wulandari", "teller123", "TELLER"),
    ("cs01", "Budi Santoso", "cs12345", "CS"),
)

BIAYA_ANTARBANK = 2500
SALDO_MINIMAL = 50000      # saldo mengendap
SETORAN_AWAL = 100000
MIN_TRANSFER = 10000
MAKS_TRANSFER = 25000000
MAKS_TARIK_ATM = 5000000
MAKS_SETOR = 500000000
MAKS_SALAH_PIN = 3

pegawai = {}         # dictionary pegawai (key = id pegawai)
nasabah = {}         # dictionary nasabah (key = nomor rekening)
daftar_nik = set()   # set NIK, supaya 1 NIK hanya 1 rekening
semua_transaksi = [] # list log transaksi seluruh bank (untuk histori pegawai)

nomor_rekening_terakhir = 1000000000

# lambda: 1500000 -> Rp1.500.000
rupiah = lambda angka: "Rp" + f"{angka:,}".replace(",", ".")


# ---------- TAMPILAN ----------
def tampil_judul():
    print()
    print("=" * 44)
    print("              BANK MINI SYSTEM")
    print("          Simulasi Pelayanan Bank")
    print("=" * 44)

def tampil_garis():
    print("-" * 44)

def tekan_enter():
    input("\nTekan Enter untuk melanjutkan...")


# ---------- VALIDASI INPUT ----------
# input teks tidak boleh kosong
def input_teks(pesan):
    while True:
        teks = input(pesan).strip()
        if teks == "":
            print("  [!] Input tidak boleh kosong.")
        else:
            return teks

# input bilangan bulat positif, minimal sekian, maksimal (boleh kosong)
def input_angka(pesan, minimal=1, maksimal=None):
    while True:
        teks = input_teks(pesan)
        if not (teks.isascii() and teks.isdigit()):
            print("  [!] Hanya boleh angka bulat (tanpa huruf, titik, koma, atau minus).")
            continue
        try:
            angka = int(teks)
        except ValueError:
            print("  [!] Angka tidak valid.")
            continue
        if angka < minimal:
            print("  [!] Nilai minimal", minimal)
        elif maksimal is not None and angka > maksimal:
            print("  [!] Nilai maksimal", maksimal)
        else:
            return angka

# input angka saja dengan panjang tertentu (rekening, NIK, HP, PIN)
def input_digit(pesan, panjang_min, panjang_maks):
    while True:
        teks = input_teks(pesan)
        if not (teks.isascii() and teks.isdigit()):
            print("  [!] Hanya boleh angka 0-9.")
        elif len(teks) < panjang_min or len(teks) > panjang_maks:
            print(f"  [!] Panjang harus {panjang_min}-{panjang_maks} digit.")
        else:
            return teks

# input pilihan menu 0 sampai maks
def input_menu(maks):
    while True:
        teks = input_teks("Pilih menu : ")
        if not (teks.isascii() and teks.isdigit()):
            print("  [!] Pilihan harus berupa angka.")
            continue
        try:
            pilihan = int(teks)
        except ValueError:
            print("  [!] Pilihan tidak valid.")
            continue
        if pilihan < 0 or pilihan > maks:
            print(f"  [!] Pilihan hanya 0 sampai {maks}.")
        else:
            return pilihan

# y = True, t = False
def konfirmasi(pesan):
    while True:
        jawab = input(pesan + " (y/t): ").strip().lower()
        if jawab == "y":
            return True
        elif jawab == "t":
            return False
        print("  [!] Ketik y atau t.")

# PIN bank = 6 digit angka
def input_pin(pesan):
    return input_digit(pesan, 6, 6)

# PIN mudah ditebak ditolak, contoh 111111 / 123456
def pin_terlalu_mudah(pin):
    sama = len(set(pin)) == 1
    berurutan = pin in ("123456", "654321", "012345")
    return sama or berurutan

def buat_pin_baru():
    while True:
        pin = input_pin("Buat PIN baru (6 digit) : ")
        if pin_terlalu_mudah(pin):
            print("  [!] PIN terlalu mudah ditebak.")
            continue
        ulang = input_pin("Ulangi PIN baru         : ")
        if pin != ulang:
            print("  [!] PIN tidak sama, ulangi.")
            continue
        return pin


# ---------- FUNGSI DATA REKENING ----------
# jenis: CR = uang masuk, DB = uang keluar
def catat_mutasi(rek, jenis, keterangan, jumlah):
    nomor = len(nasabah[rek]["mutasi"]) + 1
    saldo_akhir = nasabah[rek]["saldo"]
    # tuple: catatan mutasi tidak boleh diubah
    nasabah[rek]["mutasi"].append((nomor, jenis, keterangan, jumlah, saldo_akhir))
    semua_transaksi.append((rek, nomor, jenis, keterangan, jumlah, saldo_akhir))

# CREATE rekening, mengembalikan nomor rekening
def buat_rekening(nama, nik, alamat, hp, pin, setoran, status):
    global nomor_rekening_terakhir
    nomor_rekening_terakhir += 1
    rek = str(nomor_rekening_terakhir)
    nasabah[rek] = {
        "nama": nama, "nik": nik, "alamat": alamat, "hp": hp,
        "pin": pin, "saldo": setoran, "status": status,
        "salah_pin": 0, "mutasi": [],
    }
    daftar_nik.add(nik)
    if setoran > 0:
        catat_mutasi(rek, "CR", "SETORAN AWAL", setoran)
    return rek

# cek PIN, salah 3x berturut-turut -> rekening diblokir
def cek_pin(rek, pin):
    data = nasabah[rek]
    if pin == data["pin"]:
        data["salah_pin"] = 0
        return True
    data["salah_pin"] += 1
    sisa = MAKS_SALAH_PIN - data["salah_pin"]
    if sisa <= 0:
        data["status"] = "DIBLOKIR"
        print("  [!] PIN salah 3 kali. Rekening DIBLOKIR.")
        print("      Silakan datang ke Customer Service.")
    else:
        print("  [!] PIN salah. Sisa percobaan:", sisa)
    return False

# dipakai pegawai: cari rekening lalu cocokkan NIK di KTP nasabah
def verifikasi_ktp():
    rek = input_digit("Nomor rekening          : ", 10, 10)
    if rek not in nasabah:
        print("  [!] Nomor rekening tidak ditemukan.")
        return None
    nik = input_digit("NIK di KTP (16 digit)   : ", 16, 16)
    if nik != nasabah[rek]["nik"]:
        print("  [!] NIK tidak sesuai. Layanan ditolak.")
        return None
    return rek

# slicing: 3201010101900001 -> 320101******0001
def samarkan_nik(nik):
    return nik[:6] + "******" + nik[-4:]

# nama: hanya huruf dan spasi
def input_nama(pesan):
    while True:
        nama = input_teks(pesan)
        if len(nama) > 30:
            print("  [!] Nama maksimal 30 karakter.")
        elif nama.replace(" ", "").isalpha():
            return nama.title()
        else:
            print("  [!] Nama hanya boleh huruf dan spasi.")

# alamat: minimal 5 karakter
def input_alamat(pesan):
    while True:
        alamat = input_teks(pesan)
        if len(alamat) >= 5:
            return alamat
        print("  [!] Alamat terlalu pendek (minimal 5 karakter).")

# isi data diri (registrasi mandiri & buka rekening di CS)
def input_data_diri():
    nama = input_nama("Nama sesuai KTP         : ")
    while True:
        nik = input_digit("NIK (16 digit)          : ", 16, 16)
        if nik in daftar_nik:
            print("  [!] NIK sudah terdaftar.")
        else:
            break
    alamat = input_alamat("Alamat                  : ")
    while True:
        hp = input_digit("No. HP (08xxxxxxxxxx)  : ", 10, 13)
        if hp.startswith("08"):
            break
        print("  [!] Nomor HP harus diawali 08.")
    return nama, nik, alamat, hp

def tampil_data_nasabah(rek):
    data = nasabah[rek]
    print("No. Rekening :", rek)
    print("Nama         :", data["nama"])
    print("NIK          :", samarkan_nik(data["nik"]))
    print("Alamat       :", data["alamat"])
    print("No. HP       :", data["hp"])
    print("Status       :", data["status"])
    print("Saldo        :", rupiah(data["saldo"]))


# ============================================================
#  FITUR NASABAH
# ============================================================
# Registrasi mandiri: rekening BELUM AKTIF sampai setoran awal di teller
def registrasi_mandiri():
    tampil_judul()
    print("      REGISTRASI NASABAH BARU (MANDIRI)")
    tampil_garis()
    nama, nik, alamat, hp = input_data_diri()
    pin = buat_pin_baru()
    rek = buat_rekening(nama, nik, alamat, hp, pin, 0, "BELUM AKTIF")
    print("\nRegistrasi BERHASIL!")
    print("Nomor rekening :", rek)
    print("Atas nama      :", nama)
    print("Status         : BELUM AKTIF")
    print("Setoran awal minimal", rupiah(SETORAN_AWAL), "di Teller agar rekening aktif.")

# Login seperti ATM / mobile banking: nomor rekening + PIN 6 digit
def login_nasabah():
    tampil_judul()
    print("     LOGIN NASABAH (ATM / MOBILE BANKING)")
    tampil_garis()
    rek = input_digit("Nomor rekening (10 digit): ", 10, 10)
    pin = input_pin("PIN (6 digit)            : ")
    # pesan dibuat umum supaya rekening orang lain tidak bisa ditebak
    if rek not in nasabah:
        print("  [!] Nomor rekening atau PIN salah.")
        return None
    if nasabah[rek]["status"] == "BELUM AKTIF":
        print("  [!] Rekening belum aktif.")
        print("      Lakukan setoran awal", rupiah(SETORAN_AWAL), "di Teller.")
        return None
    if nasabah[rek]["status"] == "DIBLOKIR":
        print("  [!] Rekening DIBLOKIR. Hubungi Customer Service.")
        return None
    if cek_pin(rek, pin):
        return rek
    return None

def cek_saldo(rek):
    print("\n--- INFORMASI SALDO ---")
    print("Nama            :", nasabah[rek]["nama"])
    print("No. Rekening    :", rek)
    print("Saldo           :", rupiah(nasabah[rek]["saldo"]))
    print("Saldo mengendap :", rupiah(SALDO_MINIMAL))

def tarik_tunai_atm(rek):
    print("\n--- TARIK TUNAI (ATM) ---")
    print("Kelipatan Rp50.000, maksimal", rupiah(MAKS_TARIK_ATM))
    jumlah = input_angka("Jumlah penarikan : Rp", 50000)
    if jumlah % 50000 != 0:
        print("  [!] Jumlah harus kelipatan Rp50.000.")
    elif jumlah > MAKS_TARIK_ATM:
        print("  [!] Melebihi batas penarikan.")
    elif nasabah[rek]["saldo"] - jumlah < SALDO_MINIMAL:
        print("  [!] Saldo tidak cukup (sisa saldo minimal", rupiah(SALDO_MINIMAL) + ").")
    else:
        nasabah[rek]["saldo"] -= jumlah
        catat_mutasi(rek, "DB", "TARIK TUNAI ATM", jumlah)
        print("Penarikan BERHASIL. Sisa saldo:", rupiah(nasabah[rek]["saldo"]))

def transfer_sesama(rek):
    print("\n--- TRANSFER SESAMA BANK MINI (GRATIS) ---")
    tujuan = input_digit("Rekening tujuan (10 digit): ", 10, 10)
    if tujuan == rek:
        print("  [!] Tidak bisa transfer ke rekening sendiri.")
        return
    if tujuan not in nasabah or nasabah[tujuan]["status"] != "AKTIF":
        print("  [!] Rekening tujuan tidak ditemukan / tidak aktif.")
        return
    print("Nama penerima :", nasabah[tujuan]["nama"])
    nominal = input_angka("Nominal transfer : Rp", MIN_TRANSFER)
    if nominal > MAKS_TRANSFER:
        print("  [!] Melebihi batas transfer", rupiah(MAKS_TRANSFER))
        return
    if nasabah[rek]["saldo"] - nominal < SALDO_MINIMAL:
        print("  [!] Saldo tidak cukup.")
        return
    if not konfirmasi("Transfer " + rupiah(nominal) + " ke " + nasabah[tujuan]["nama"] + "?"):
        print("Transfer dibatalkan.")
        return
    pin = input_pin("Masukkan PIN untuk konfirmasi: ")
    if not cek_pin(rek, pin):
        return
    nasabah[rek]["saldo"] -= nominal
    nasabah[tujuan]["saldo"] += nominal
    catat_mutasi(rek, "DB", "TRF KE " + tujuan, nominal)
    catat_mutasi(tujuan, "CR", "TRF DARI " + rek, nominal)
    print("Transfer BERHASIL. Sisa saldo:", rupiah(nasabah[rek]["saldo"]))

def transfer_antarbank(rek):
    print("\n--- TRANSFER ANTARBANK ---")
    print("Biaya admin:", rupiah(BIAYA_ANTARBANK))
    for i in range(len(BANK_LAIN)):
        print(f"  {i + 1}. {BANK_LAIN[i]}")
    pilihan = input_angka("Pilih bank tujuan : ", 1)
    if pilihan > len(BANK_LAIN):
        print("  [!] Bank tidak ada dalam daftar.")
        return
    bank = BANK_LAIN[pilihan - 1]
    tujuan = input_digit("No. rekening tujuan (10-16 digit): ", 10, 16)
    nominal = input_angka("Nominal transfer : Rp", MIN_TRANSFER)
    total = nominal + BIAYA_ANTARBANK
    if nominal > MAKS_TRANSFER:
        print("  [!] Melebihi batas transfer", rupiah(MAKS_TRANSFER))
        return
    if nasabah[rek]["saldo"] - total < SALDO_MINIMAL:
        print("  [!] Saldo tidak cukup (nominal + biaya admin).")
        return
    print("Tujuan :", bank, "-", tujuan)
    print("Total  :", rupiah(total), "(termasuk biaya admin)")
    if not konfirmasi("Lanjutkan transfer?"):
        print("Transfer dibatalkan.")
        return
    pin = input_pin("Masukkan PIN untuk konfirmasi: ")
    if not cek_pin(rek, pin):
        return
    nasabah[rek]["saldo"] -= nominal
    catat_mutasi(rek, "DB", "TRF " + bank.upper() + " " + tujuan, nominal)
    nasabah[rek]["saldo"] -= BIAYA_ANTARBANK
    catat_mutasi(rek, "DB", "BIAYA TRF ANTARBANK", BIAYA_ANTARBANK)
    print("Transfer BERHASIL. Sisa saldo:", rupiah(nasabah[rek]["saldo"]))

# cetak tabel mutasi (dipakai nasabah dan pegawai)
def cetak_mutasi(daftar):
    print(f"{'No':<4}{'Jns':<5}{'Keterangan':<26}{'Jumlah':>14}{'Saldo':>15}")
    tampil_garis()
    for catatan in daftar:
        no, jenis, ket, jumlah, saldo = catatan
        print(f"{no:<4}{jenis:<5}{ket[:24]:<26}{rupiah(jumlah):>14}{rupiah(saldo):>15}")

def lihat_mutasi(rek):
    print("\n--- MUTASI REKENING (10 transaksi terakhir) ---")
    daftar = nasabah[rek]["mutasi"][-10:]     # slicing
    if len(daftar) == 0:
        print("Belum ada transaksi.")
        return
    cetak_mutasi(daftar)
    print("CR = uang masuk, DB = uang keluar")

def ganti_pin(rek):
    print("\n--- GANTI PIN ---")
    pin_lama = input_pin("PIN lama (6 digit) : ")
    if not cek_pin(rek, pin_lama):
        return
    pin_baru = buat_pin_baru()
    if pin_baru == pin_lama:
        print("  [!] PIN baru tidak boleh sama dengan PIN lama.")
    else:
        nasabah[rek]["pin"] = pin_baru
        print("PIN berhasil diganti.")

def menu_nasabah(rek):
    while True:
        tampil_judul()
        print("Selamat datang,", nasabah[rek]["nama"])
        print("Rekening :", rek)
        tampil_garis()
        print("1. Cek Saldo")
        print("2. Tarik Tunai (ATM)")
        print("3. Transfer Sesama Bank Mini")
        print("4. Transfer Antarbank")
        print("5. Mutasi Rekening")
        print("6. Ganti PIN")
        print("0. Logout")
        pilihan = input_menu(6)

        if pilihan == 1:
            cek_saldo(rek)
        elif pilihan == 2:
            tarik_tunai_atm(rek)
        elif pilihan == 3:
            transfer_sesama(rek)
        elif pilihan == 4:
            transfer_antarbank(rek)
        elif pilihan == 5:
            lihat_mutasi(rek)
        elif pilihan == 6:
            ganti_pin(rek)
        else:
            print("Anda telah logout. Terima kasih.")
            break

        # PIN salah 3x saat transaksi -> sesi dihentikan
        if nasabah[rek]["status"] != "AKTIF":
            print("Sesi dihentikan karena rekening diblokir.")
            tekan_enter()
            break
        tekan_enter()


# ============================================================
#  FITUR PEGAWAI BANK
# ============================================================
# Login pegawai: ID + password, 3 kali kesempatan
def login_pegawai():
    tampil_judul()
    print("            LOGIN PEGAWAI BANK")
    tampil_garis()
    for percobaan in range(MAKS_SALAH_PIN):
        id_pegawai = input_teks("ID Pegawai : ").lower()
        password = input_teks("Password   : ")
        if id_pegawai in pegawai and pegawai[id_pegawai]["password"] == password:
            return id_pegawai
        print("  [!] ID atau password salah. Sisa percobaan:", MAKS_SALAH_PIN - percobaan - 1)
    return None

# READ: histori seluruh transaksi satu nasabah (Teller & CS)
def histori_transaksi_nasabah():
    print("\n--- HISTORI TRANSAKSI NASABAH ---")
    rek = verifikasi_ktp()
    if rek is None:
        return
    print("Nama :", nasabah[rek]["nama"], "| Status :", nasabah[rek]["status"])
    daftar = nasabah[rek]["mutasi"]
    if len(daftar) == 0:
        print("Belum ada transaksi.")
        return
    cetak_mutasi(daftar)
    masuk = 0
    keluar = 0
    for catatan in daftar:
        no, jenis, ket, jumlah, saldo = catatan
        if jenis == "CR":
            masuk += jumlah
        else:
            keluar += jumlah
    tampil_garis()
    print("Jumlah transaksi  :", len(daftar))
    print("Total uang masuk  :", rupiah(masuk))
    print("Total uang keluar :", rupiah(keluar))

# ---------- TELLER ----------
def setor_tunai():
    print("\n--- SETOR TUNAI ---")
    rek = input_digit("Nomor rekening tujuan : ", 10, 10)
    if rek not in nasabah:
        print("  [!] Nomor rekening tidak ditemukan.")
        return
    print("Nama pemilik :", nasabah[rek]["nama"])
    jumlah = input_angka("Jumlah setoran : Rp", 10000, MAKS_SETOR)
    if not konfirmasi("Terima uang " + rupiah(jumlah) + " dari nasabah?"):
        print("Setoran dibatalkan.")
        return
    nasabah[rek]["saldo"] += jumlah
    catat_mutasi(rek, "CR", "SETOR TUNAI TELLER", jumlah)
    print("Setoran BERHASIL. Saldo sekarang:", rupiah(nasabah[rek]["saldo"]))
    # rekening hasil registrasi aktif setelah setoran awal terpenuhi
    if nasabah[rek]["status"] == "BELUM AKTIF":
        if nasabah[rek]["saldo"] >= SETORAN_AWAL:
            nasabah[rek]["status"] = "AKTIF"
            print("Rekening sekarang AKTIF.")
        else:
            print("Rekening belum aktif (setoran awal minimal", rupiah(SETORAN_AWAL) + ").")

def tarik_tunai_teller():
    print("\n--- TARIK TUNAI DI TELLER ---")
    rek = verifikasi_ktp()
    if rek is None:
        return
    if nasabah[rek]["status"] != "AKTIF":
        print("  [!] Rekening tidak aktif, penarikan ditolak.")
        return
    print("Nama pemilik :", nasabah[rek]["nama"])
    jumlah = input_angka("Jumlah penarikan : Rp", 50000)
    if nasabah[rek]["saldo"] - jumlah < SALDO_MINIMAL:
        print("  [!] Saldo tidak cukup (sisa saldo minimal", rupiah(SALDO_MINIMAL) + ").")
        return
    if not konfirmasi("Serahkan uang " + rupiah(jumlah) + " kepada nasabah?"):
        print("Penarikan dibatalkan.")
        return
    nasabah[rek]["saldo"] -= jumlah
    catat_mutasi(rek, "DB", "TARIK TUNAI TELLER", jumlah)
    print("Penarikan BERHASIL. Sisa saldo:", rupiah(nasabah[rek]["saldo"]))

def menu_teller(nama):
    while True:
        tampil_judul()
        print("TELLER :", nama)
        tampil_garis()
        print("1. Setor Tunai")
        print("2. Tarik Tunai")
        print("3. Histori Transaksi Nasabah")
        print("0. Logout")
        pilihan = input_menu(3)

        if pilihan == 1:
            setor_tunai()
        elif pilihan == 2:
            tarik_tunai_teller()
        elif pilihan == 3:
            histori_transaksi_nasabah()
        else:
            print("Teller logout.")
            break
        tekan_enter()

# ---------- CUSTOMER SERVICE ----------
# CREATE: buka rekening di kantor cabang (langsung aktif)
def buka_rekening():
    print("\n--- BUKA REKENING TABUNGAN BARU ---")
    print("Setoran awal minimal", rupiah(SETORAN_AWAL))
    nama, nik, alamat, hp = input_data_diri()
    setoran = input_angka("Setoran awal : Rp", SETORAN_AWAL, MAKS_SETOR)
    pin = buat_pin_baru()
    print("\nNama:", nama, "| NIK:", samarkan_nik(nik), "| Setoran:", rupiah(setoran))
    if konfirmasi("Data sudah benar dan buka rekening?"):
        rek = buat_rekening(nama, nik, alamat, hp, pin, setoran, "AKTIF")
        print("\nRekening BERHASIL dibuat! Nomor rekening:", rek)
    else:
        print("Pembukaan rekening dibatalkan.")

# READ: semua nasabah
def daftar_semua_nasabah():
    print("\n--- DAFTAR NASABAH ---")
    if len(nasabah) == 0:
        print("Belum ada nasabah.")
        return
    print(f"{'No Rekening':<13}{'Nama':<19}{'Status':<12}{'Saldo':>15}")
    tampil_garis()
    for rek in sorted(nasabah):
        data = nasabah[rek]
        print(f"{rek:<13}{data['nama'][:17]:<19}{data['status']:<12}{rupiah(data['saldo']):>15}")
    tampil_garis()
    print("Jumlah nasabah :", len(nasabah))

# READ: cari berdasarkan nomor rekening atau nama
def cari_nasabah():
    print("\n--- CARI NASABAH ---")
    kata = input_teks("Nomor rekening / nama : ").lower()
    ditemukan = 0
    for rek in nasabah:
        if kata == rek or kata in nasabah[rek]["nama"].lower():
            print()
            tampil_data_nasabah(rek)
            ditemukan += 1
    if ditemukan == 0:
        print("  [!] Data nasabah tidak ditemukan.")

# UPDATE: alamat / nomor HP
def ubah_data_nasabah():
    print("\n--- UBAH DATA NASABAH ---")
    rek = verifikasi_ktp()
    if rek is None:
        return
    tampil_data_nasabah(rek)
    print("\n1. Ubah alamat")
    print("2. Ubah nomor HP")
    print("0. Batal")
    pilihan = input_menu(2)
    if pilihan == 1:
        nasabah[rek]["alamat"] = input_alamat("Alamat baru : ")
        print("Alamat berhasil diubah.")
    elif pilihan == 2:
        while True:
            hp = input_digit("No. HP baru : ", 10, 13)
            if hp.startswith("08"):
                break
            print("  [!] Nomor HP harus diawali 08.")
        nasabah[rek]["hp"] = hp
        print("Nomor HP berhasil diubah.")

# UPDATE: reset PIN dan buka blokir
def reset_pin():
    print("\n--- RESET PIN / BUKA BLOKIR ---")
    rek = verifikasi_ktp()
    if rek is None:
        return
    print("Nama   :", nasabah[rek]["nama"])
    print("Status :", nasabah[rek]["status"])
    if konfirmasi("Reset PIN rekening ini?"):
        nasabah[rek]["pin"] = buat_pin_baru()
        nasabah[rek]["salah_pin"] = 0
        if nasabah[rek]["status"] == "DIBLOKIR":
            nasabah[rek]["status"] = "AKTIF"
        print("PIN berhasil direset. Status rekening:", nasabah[rek]["status"])

# UPDATE: blokir rekening (kartu hilang)
def blokir_rekening():
    print("\n--- BLOKIR REKENING (KARTU HILANG) ---")
    rek = verifikasi_ktp()
    if rek is None:
        return
    if nasabah[rek]["status"] != "AKTIF":
        print("Rekening berstatus", nasabah[rek]["status"], "- tidak bisa diblokir.")
    elif konfirmasi("Blokir rekening " + rek + "?"):
        nasabah[rek]["status"] = "DIBLOKIR"
        print("Rekening berhasil diblokir.")

# DELETE: tutup rekening
def tutup_rekening():
    print("\n--- TUTUP REKENING ---")
    rek = verifikasi_ktp()
    if rek is None:
        return
    tampil_data_nasabah(rek)
    print("\nSaldo dibayarkan tunai ke nasabah:", rupiah(nasabah[rek]["saldo"]))
    if konfirmasi("Yakin tutup rekening ini?"):
        saldo_akhir = nasabah[rek]["saldo"]
        if saldo_akhir > 0:
            nasabah[rek]["saldo"] = 0
            catat_mutasi(rek, "DB", "TUTUP REKENING", saldo_akhir)
        daftar_nik.discard(nasabah[rek]["nik"])
        del nasabah[rek]
        print("Rekening", rek, "telah ditutup.")
    else:
        print("Penutupan dibatalkan.")

def menu_cs(nama):
    while True:
        tampil_judul()
        print("CUSTOMER SERVICE :", nama)
        tampil_garis()
        print("1. Buka Rekening Baru")
        print("2. Daftar Seluruh Nasabah")
        print("3. Cari Nasabah")
        print("4. Ubah Data Nasabah")
        print("5. Reset PIN / Buka Blokir")
        print("6. Blokir Rekening")
        print("7. Tutup Rekening")
        print("8. Histori Transaksi Nasabah")
        print("0. Logout")
        pilihan = input_menu(8)

        if pilihan == 1:
            buka_rekening()
        elif pilihan == 2:
            daftar_semua_nasabah()
        elif pilihan == 3:
            cari_nasabah()
        elif pilihan == 4:
            ubah_data_nasabah()
        elif pilihan == 5:
            reset_pin()
        elif pilihan == 6:
            blokir_rekening()
        elif pilihan == 7:
            tutup_rekening()
        elif pilihan == 8:
            histori_transaksi_nasabah()
        else:
            print("Customer Service logout.")
            break
        tekan_enter()

# ---------- ADMIN: HISTORI SELURUH BANK & CRUD PEGAWAI ----------
# READ: histori transaksi semua nasabah, bisa disaring masuk / keluar
def histori_semua_transaksi():
    print("\n--- HISTORI TRANSAKSI SELURUH BANK ---")
    print("1. Semua transaksi")
    print("2. Uang masuk (CR)")
    print("3. Uang keluar (DB)")
    print("0. Batal")
    pilihan = input_menu(3)
    if pilihan == 0:
        return
    hasil = []
    for catatan in semua_transaksi:
        jenis = catatan[2]
        if pilihan == 1 or (pilihan == 2 and jenis == "CR") or (pilihan == 3 and jenis == "DB"):
            hasil.append(catatan)
    if len(hasil) == 0:
        print("Belum ada transaksi.")
        return
    terakhir = hasil[-20:]     # slicing: 20 transaksi terakhir
    print(f"\nMenampilkan {len(terakhir)} dari {len(hasil)} transaksi terakhir")
    print(f"{'Rekening':<12}{'Jns':<5}{'Keterangan':<26}{'Jumlah':>14}")
    tampil_garis()
    for catatan in terakhir:
        rek, no, jenis, ket, jumlah, saldo = catatan
        print(f"{rek:<12}{jenis:<5}{ket[:24]:<26}{rupiah(jumlah):>14}")
    total = 0
    for catatan in hasil:
        total += catatan[4]
    tampil_garis()
    print("Total nilai transaksi :", rupiah(total))
    print("(Transfer sesama bank tercatat 2x: keluar dan masuk)")

def jumlah_admin():
    jumlah = 0
    for id_pegawai in pegawai:
        if pegawai[id_pegawai]["jabatan"] == "ADMIN":
            jumlah += 1
    return jumlah

def input_jabatan():
    for i in range(len(JABATAN)):
        print(f"  {i + 1}. {JABATAN[i]}")
    while True:
        pilihan = input_angka("Pilih jabatan : ", 1)
        if pilihan <= len(JABATAN):
            return JABATAN[pilihan - 1]
        print("  [!] Pilihan jabatan tidak ada.")

def input_password():
    while True:
        password = input_teks("Password (min. 6 karakter) : ")
        if len(password) < 6:
            print("  [!] Password minimal 6 karakter.")
        else:
            return password

# CREATE
def tambah_pegawai():
    print("\n--- TAMBAH PEGAWAI ---")
    while True:
        id_baru = input_teks("ID pegawai (huruf/angka, 4-12 karakter) : ").lower()
        if not (id_baru.isascii() and id_baru.isalnum()) or len(id_baru) < 4 or len(id_baru) > 12:
            print("  [!] ID harus huruf/angka saja, 4-12 karakter.")
        elif id_baru in pegawai:
            print("  [!] ID sudah dipakai.")
        else:
            break
    nama = input_nama("Nama pegawai : ")
    password = input_password()
    jabatan = input_jabatan()
    pegawai[id_baru] = {"nama": nama, "password": password, "jabatan": jabatan}
    print("Pegawai", nama, "berhasil ditambahkan sebagai", jabatan)

# READ
def daftar_pegawai():
    print("\n--- DAFTAR PEGAWAI ---")
    print(f"{'ID':<14}{'Nama':<22}{'Jabatan':<10}")
    tampil_garis()
    for id_pegawai in sorted(pegawai):
        data = pegawai[id_pegawai]
        print(f"{id_pegawai:<14}{data['nama']:<22}{data['jabatan']:<10}")
    print("Jumlah pegawai :", len(pegawai))

# UPDATE
def ubah_pegawai():
    print("\n--- UBAH DATA PEGAWAI ---")
    id_pegawai = input_teks("ID pegawai yang diubah : ").lower()
    if id_pegawai not in pegawai:
        print("  [!] ID pegawai tidak ditemukan.")
        return
    data = pegawai[id_pegawai]
    print("Nama    :", data["nama"])
    print("Jabatan :", data["jabatan"])
    print("\n1. Ubah nama")
    print("2. Ubah password")
    print("3. Ubah jabatan")
    print("0. Batal")
    pilihan = input_menu(3)
    if pilihan == 1:
        data["nama"] = input_nama("Nama pegawai : ")
        print("Nama berhasil diubah.")
    elif pilihan == 2:
        data["password"] = input_password()
        print("Password berhasil diubah.")
    elif pilihan == 3:
        jabatan_baru = input_jabatan()
        if data["jabatan"] == "ADMIN" and jabatan_baru != "ADMIN" and jumlah_admin() == 1:
            print("  [!] Tidak bisa, ini satu-satunya Admin.")
        else:
            data["jabatan"] = jabatan_baru
            print("Jabatan berhasil diubah menjadi", jabatan_baru)

# DELETE
def hapus_pegawai(id_login):
    print("\n--- HAPUS PEGAWAI ---")
    id_pegawai = input_teks("ID pegawai yang dihapus : ").lower()
    if id_pegawai not in pegawai:
        print("  [!] ID pegawai tidak ditemukan.")
    elif id_pegawai == id_login:
        print("  [!] Tidak bisa menghapus akun yang sedang dipakai.")
    elif pegawai[id_pegawai]["jabatan"] == "ADMIN" and jumlah_admin() == 1:
        print("  [!] Tidak bisa menghapus satu-satunya Admin.")
    elif konfirmasi("Hapus pegawai " + pegawai[id_pegawai]["nama"] + "?"):
        del pegawai[id_pegawai]
        print("Pegawai berhasil dihapus.")

def menu_admin(id_login):
    while True:
        tampil_judul()
        print("ADMIN :", pegawai[id_login]["nama"])
        tampil_garis()
        print("1. Tambah Pegawai")
        print("2. Daftar Pegawai")
        print("3. Ubah Data Pegawai")
        print("4. Hapus Pegawai")
        print("5. Histori Transaksi Seluruh Bank")
        print("0. Logout")
        pilihan = input_menu(5)

        if pilihan == 1:
            tambah_pegawai()
        elif pilihan == 2:
            daftar_pegawai()
        elif pilihan == 3:
            ubah_pegawai()
        elif pilihan == 4:
            hapus_pegawai(id_login)
        elif pilihan == 5:
            histori_semua_transaksi()
        else:
            print("Admin logout.")
            break
        tekan_enter()


# ============================================================
#  PROGRAM UTAMA
# ============================================================
# pindahkan data tuple pegawai awal ke dictionary (supaya bisa di-CRUD)
def isi_data_pegawai():
    for data in DATA_PEGAWAI_AWAL:
        id_pegawai, nama, password, jabatan = data
        pegawai[id_pegawai] = {"nama": nama, "password": password, "jabatan": jabatan}

def main():
    isi_data_pegawai()
    while True:
        tampil_judul()
        print("1. Login Nasabah (ATM / Mobile Banking)")
        print("2. Registrasi Nasabah Baru")
        print("3. Login Pegawai Bank")
        print("0. Keluar Program")
        pilihan = input_menu(3)

        if pilihan == 1:
            rek = login_nasabah()
            if rek is not None:
                menu_nasabah(rek)
            else:
                tekan_enter()
        elif pilihan == 2:
            registrasi_mandiri()
            tekan_enter()
        elif pilihan == 3:
            id_pegawai = login_pegawai()
            if id_pegawai is None:
                print("  [!] Terlalu banyak percobaan.")
                tekan_enter()
            elif pegawai[id_pegawai]["jabatan"] == "TELLER":
                menu_teller(pegawai[id_pegawai]["nama"])
            elif pegawai[id_pegawai]["jabatan"] == "CS":
                menu_cs(pegawai[id_pegawai]["nama"])
            else:
                menu_admin(id_pegawai)
        else:
            print("\nTerima kasih. Program selesai.")
            break

try:
    main()
except (EOFError, KeyboardInterrupt):
    print("\n\nProgram dihentikan.")
