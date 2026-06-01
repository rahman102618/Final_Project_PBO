from django.contrib import admin

from .models import (
    Daerah,
    AdminProfile,
    Petugas,
    Pelanggan,
    Mobil,
    Rental,
    Pembayaran,
    Denda,
    Perawatan
)


@admin.register(Daerah)
class DaerahAdmin(admin.ModelAdmin):
    list_display = ("id", "nama_daerah")
    search_fields = ("nama_daerah",)


@admin.register(AdminProfile)
class AdminProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "level_akses")


@admin.register(Petugas)
class PetugasAdmin(admin.ModelAdmin):
    list_display = ("id", "nama_petugas", "shift_kerja")
    search_fields = ("nama_petugas", "shift_kerja")


@admin.register(Pelanggan)
class PelangganAdmin(admin.ModelAdmin):
    list_display = ("id", "nama", "no_hp", "no_ktp", "email")
    search_fields = ("nama", "no_hp", "email")


@admin.register(Mobil)
class MobilAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nama_mobil",
        "merk",
        "tipe",
        "tahun",
        "warna",
        "plat_nomor",
        "harga_per_hari",
        "status_mobil",
    )
    search_fields = ("nama_mobil", "merk", "tipe", "plat_nomor")
    list_filter = ("status_mobil", "daerah")
    filter_horizontal = ("daerah",)


@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "pelanggan",
        "mobil",
        "petugas",
        "tanggal_rental",
        "tanggal_kembali",
        "lama_sewa",
        "satuan_waktu",
        "total_biaya",
        "status_rental",
        "sudah_kembali",
    )
    list_filter = ("status_rental", "satuan_waktu", "sudah_kembali")
    search_fields = ("pelanggan__nama", "mobil__nama_mobil", "mobil__plat_nomor")


@admin.register(Pembayaran)
class PembayaranAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "pelanggan",
        "rental",
        "tanggal_bayar",
        "metode_pembayaran",
        "total_pembayaran",
        "status_pembayaran",
    )
    list_filter = ("metode_pembayaran", "status_pembayaran")


@admin.register(Denda)
class DendaAdmin(admin.ModelAdmin):
    list_display = ("id", "rental", "jenis_denda", "jumlah_denda")
    search_fields = ("jenis_denda", "rental__pelanggan__nama")


@admin.register(Perawatan)
class PerawatanAdmin(admin.ModelAdmin):
    list_display = ("id", "mobil", "tanggal_servis", "jenis_servis", "biaya_servis")
    search_fields = ("mobil__nama_mobil", "jenis_servis")