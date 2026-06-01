from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Daerah(models.Model):
    nama_daerah = models.CharField(max_length=100)

    def tambah_daerah(self):
        return f"Daerah {self.nama_daerah} berhasil ditambahkan"

    def update_daerah(self):
        return f"Daerah {self.nama_daerah} berhasil diperbarui"

    def hapus_daerah(self):
        return f"Daerah {self.nama_daerah} berhasil dihapus"

    def __str__(self):
        return self.nama_daerah

class AdminProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    level_akses = models.CharField(max_length=50, default="Admin")

    def tambah_mobil(self):
        return "Admin menambah mobil"

    def kelola_user(self):
        return "Admin mengelola user"

    def kelola_data(self):
        return "Admin mengelola data"

    def laporan(self):
        return "Admin melihat laporan"

    def __str__(self):
        return f"{self.user.username} - {self.level_akses}"

class Petugas(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        blank=True,
        null=True
    )
    nama_petugas = models.CharField(max_length=100)
    shift_kerja = models.CharField(
        max_length=50,
        choices=[
            ("Pagi", "Pagi"),
            ("Siang", "Siang"),
            ("Malam", "Malam"),
        ],
        default="Pagi"
    )

    def cek_mobil(self):
        return "Petugas mengecek mobil"

    def validasi_rental(self):
        return "Petugas melakukan validasi rental"

    def proses_rental(self):
        return "Petugas memproses rental"

    def konfirmasi_rental(self):
        return "Petugas mengonfirmasi rental"

    def __str__(self):
        return self.nama_petugas

class Pelanggan(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="pelanggan"
    )
    
    nama = models.CharField(max_length=100)
    alamat = models.TextField()
    no_hp = models.CharField(max_length=20)
    no_ktp = models.CharField(max_length=30, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)

    def registrasi(self):
        return f"{self.nama} berhasil registrasi"

    def booking_mobil(self):
        return f"{self.nama} melakukan booking mobil"

    def ubah_data(self):
        return f"Data {self.nama} berhasil diubah"

    def __str__(self):
        return self.nama

class Mobil(models.Model):
    STATUS_MOBIL_CHOICES = [
        ("Tersedia", "Tersedia"),
        ("Disewa", "Disewa"),
        ("Perawatan", "Perawatan"),
    ]

    daerah = models.ManyToManyField(
        Daerah,
        related_name="mobil",
        blank=True
    )

    nama_mobil = models.CharField(max_length=100)
    merk = models.CharField(max_length=100)
    tipe = models.CharField(max_length=100)
    tahun = models.IntegerField(default=2024)
    warna = models.CharField(max_length=50, default="-")
    plat_nomor = models.CharField(max_length=30, default="-")

    harga_per_hari = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    manual_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    matic_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    kursi = models.IntegerField(default=5)
    bagasi = models.IntegerField(default=2)
    bensin = models.CharField(max_length=50, default="Bensin")

    # pakai CharField agar bisa isi /static/images/mobil/hrv.png
    foto = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Contoh: /static/images/mobil/avanza.png"
    )

    status = models.BooleanField(default=True)

    status_mobil = models.CharField(
        max_length=30,
        choices=STATUS_MOBIL_CHOICES,
        default="Tersedia"
    )

    def tersedia(self):
        self.status = True
        self.status_mobil = "Tersedia"
        self.save()

    def disewa(self):
        self.status = False
        self.status_mobil = "Disewa"
        self.save()

    def perawatan(self):
        self.status = False
        self.status_mobil = "Perawatan"
        self.save()

    def update_status(self, status_baru):
        self.status_mobil = status_baru

        if status_baru == "Tersedia":
            self.status = True
        else:
            self.status = False

        self.save()

    def save(self, *args, **kwargs):
        if self.status_mobil == "Tersedia":
            self.status = True
        else:
            self.status = False

        super().save(*args, **kwargs)

    def hitung_harga(self, transmisi="Manual"):
        if transmisi == "Matic":
            return self.matic_price
        return self.manual_price

    def __str__(self):
        return f"{self.nama_mobil} - {self.plat_nomor}"

class Rental(models.Model):
    STATUS_RENTAL_CHOICES = [
        ("Diproses", "Diproses"),
        ("Disetujui", "Disetujui"),
        ("Selesai", "Selesai"),
        ("Dikembalikan", "Dikembalikan"),
        ("Dibatalkan", "Dibatalkan"),
    ]

    SATUAN_WAKTU_CHOICES = [
        ("Hari", "Hari"),
        ("Minggu", "Minggu"),
        ("Bulan", "Bulan"),
    ]

    LAYANAN_CHOICES = [
        ("Dengan Pengemudi", "Dengan Pengemudi"),
        ("Lepas Kunci", "Lepas Kunci"),
    ]

    TRANSMISI_CHOICES = [
        ("Manual", "Manual"),
        ("Matic", "Matic"),
    ]

    pelanggan = models.ForeignKey(
        Pelanggan,
        on_delete=models.CASCADE,
        related_name="rental"
    )
    mobil = models.ForeignKey(
        Mobil,
        on_delete=models.CASCADE,
        related_name="rental"
    )
    petugas = models.ForeignKey(
        Petugas,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="rental"
    )

    tanggal_rental = models.DateField()
    tanggal_kembali = models.DateField(blank=True, null=True)

    jam_jemput = models.CharField(max_length=20, blank=True, null=True)
    layanan = models.CharField(
        max_length=50,
        choices=LAYANAN_CHOICES,
        default="Dengan Pengemudi"
    )
    transmisi = models.CharField(
        max_length=50,
        choices=TRANSMISI_CHOICES,
        default="Manual"
    )

    alamat_jemput = models.TextField(blank=True, null=True)
    catatan = models.TextField(blank=True, null=True)

    lama_sewa = models.IntegerField(default=1)
    satuan_waktu = models.CharField(
        max_length=20,
        choices=SATUAN_WAKTU_CHOICES,
        default="Hari"
    )

    total_biaya = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    status_rental = models.CharField(
        max_length=50,
        choices=STATUS_RENTAL_CHOICES,
        default="Diproses"
    )

    sudah_kembali = models.BooleanField(default=False)

    def hitung_durasi_hari(self):
        if self.satuan_waktu == "Minggu":
            return self.lama_sewa * 7
        if self.satuan_waktu == "Bulan":
            return self.lama_sewa * 30
        return self.lama_sewa

    def hitung_biaya(self):
        harga = self.mobil.hitung_harga(self.transmisi)
        durasi = self.hitung_durasi_hari()

        biaya_driver = 0
        if self.layanan == "Dengan Pengemudi":
            biaya_driver = 150000 * durasi

        self.total_biaya = (harga * durasi) + biaya_driver
        return self.total_biaya

    def proses_rental(self):
        self.status_rental = "Disetujui"
        self.sudah_kembali = False
        self.mobil.disewa()
        self.save()

    def selesai_rental(self):
        self.status_rental = "Selesai"
        self.sudah_kembali = True
        self.mobil.update_status("Tersedia")
        self.save()

    def batalkan_rental(self):
        self.status_rental = "Dibatalkan"
        self.mobil.update_status("Tersedia")
        self.save()

    def save(self, *args, **kwargs):
        if self.mobil_id:
            self.hitung_biaya()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.pelanggan.nama} - {self.mobil.nama_mobil}"
    
    def verifikasi_pengembalian(self):
        self.status_rental = "Dikembalikan"
        self.sudah_kembali = True
        self.mobil.update_status("Tersedia")
        self.save()

class Pembayaran(models.Model):
    METODE_CHOICES = [
        ("QRIS", "QRIS"),
        ("Cash", "Cash"),
    ]

    STATUS_PEMBAYARAN_CHOICES = [
        ("Belum Dibayar", "Belum Dibayar"),
        ("Sudah Dibayar", "Sudah Dibayar"),
        ("Terverifikasi", "Terverifikasi"),
    ]

    pelanggan = models.ForeignKey(
        Pelanggan,
        on_delete=models.CASCADE,
        related_name="pembayaran"
    )
    rental = models.ForeignKey(
        Rental,
        on_delete=models.CASCADE,
        related_name="pembayaran",
        blank=True,
        null=True
    )

    tanggal_bayar = models.DateField(default=timezone.now)

    metode_pembayaran = models.CharField(
        max_length=50,
        choices=METODE_CHOICES,
        default="QRIS"
    )

    total_pembayaran = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    status_pembayaran = models.CharField(
        max_length=50,
        choices=STATUS_PEMBAYARAN_CHOICES,
        default="Belum Dibayar"
    )

    def bayar(self):
        self.status_pembayaran = "Sudah Dibayar"
        self.save()

    def verifikasi_pembayaran(self):
        self.status_pembayaran = "Terverifikasi"
        self.save()

    def cetak_struk(self):
        return f"Struk pembayaran atas nama {self.pelanggan.nama}"

    def save(self, *args, **kwargs):
        if self.rental and not self.total_pembayaran:
            self.total_pembayaran = self.rental.total_biaya
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.pelanggan.nama} - Rp {self.total_pembayaran}"

class Denda(models.Model):
    STATUS_DENDA_CHOICES = [
        ("Belum Dibayar", "Belum Dibayar"),
        ("Sudah Terbayar", "Sudah Terbayar"),
        ("Terverifikasi", "Terverifikasi"),
    ]

    pelanggan = models.ForeignKey(
        Pelanggan,
        on_delete=models.CASCADE,
        related_name="denda",
        blank=True,
        null=True
    )

    rental = models.ForeignKey(
        Rental,
        on_delete=models.CASCADE,
        related_name="denda",
        blank=True,
        null=True
    )

    jenis_denda = models.CharField(max_length=100)
    jumlah_denda = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    keterangan = models.TextField(blank=True, null=True)

    status_denda = models.CharField(
        max_length=50,
        choices=STATUS_DENDA_CHOICES,
        default="Belum Dibayar"
    )

    tanggal_dibuat = models.DateTimeField(default=timezone.now)
    tanggal_konfirmasi_user = models.DateTimeField(blank=True, null=True)
    tanggal_verifikasi_admin = models.DateTimeField(blank=True, null=True)

    def konfirmasi_user_sudah_bayar(self):
        self.status_denda = "Sudah Terbayar"
        self.tanggal_konfirmasi_user = timezone.now()
        self.save()

    def verifikasi_pembayaran_denda(self):
        self.status_denda = "Terverifikasi"
        self.tanggal_verifikasi_admin = timezone.now()
        self.save()

    def __str__(self):
        if self.pelanggan:
            return f"{self.pelanggan.nama} - {self.jenis_denda}"

        if self.rental and self.rental.pelanggan:
            return f"{self.rental.pelanggan.nama} - {self.jenis_denda}"

        return self.jenis_denda
    
class Perawatan(models.Model):
    STATUS_PERAWATAN_CHOICES = [
        ("Proses", "Proses"),
        ("Selesai", "Selesai"),
    ]

    mobil = models.ForeignKey(
        Mobil,
        on_delete=models.CASCADE,
        related_name="perawatan"
    )

    tanggal_servis = models.DateField(default=timezone.now)
    jenis_servis = models.CharField(max_length=100)
    biaya_servis = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )
    keterangan = models.TextField(blank=True, null=True)

    status_perawatan = models.CharField(
        max_length=50,
        choices=STATUS_PERAWATAN_CHOICES,
        default="Proses"
    )

    def tambah_riwayat(self):
        self.status_perawatan = "Proses"
        self.mobil.update_status("Perawatan")
        self.save()
        return f"{self.mobil.nama_mobil} masuk perawatan"

    def selesai_perawatan(self):
        self.status_perawatan = "Selesai"
        self.save()
        self.mobil.update_status("Tersedia")

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        if self.status_perawatan == "Proses":
            self.mobil.update_status("Perawatan")

    def __str__(self):
        return f"{self.mobil.nama_mobil} - {self.jenis_servis}"