from django.urls import path
from django.contrib.auth.views import LoginView

from . import views


urlpatterns = [
    path("", views.home, name="home"),

    path("login/", LoginView.as_view(
        template_name="rental/login.html",
        redirect_authenticated_user=True
    ), name="login"),

    path("register/", views.register_user, name="register"),
    path("logout/", views.logout_user, name="logout"),

    path("daerah/", views.daftar_daerah, name="daftar_daerah"),
    path("daerah/tambah/", views.tambah_daerah, name="tambah_daerah"),
    path("daerah/edit/<int:id>/", views.edit_daerah, name="edit_daerah"),
    path("daerah/hapus/<int:id>/", views.hapus_daerah, name="hapus_daerah"),

    path("mobil/", views.daftar_mobil, name="daftar_mobil"),
    path("mobil/tambah/", views.tambah_mobil, name="tambah_mobil"),
    path("mobil/edit/<int:id>/", views.edit_mobil, name="edit_mobil"),
    path("mobil/hapus/<int:id>/", views.hapus_mobil, name="hapus_mobil"),
    path("mobil/detail/<int:id>/", views.detail_mobil, name="detail_mobil"),

    path("pelanggan/", views.daftar_pelanggan, name="daftar_pelanggan"),
    path("pelanggan/tambah/", views.tambah_pelanggan, name="tambah_pelanggan"),

    path("petugas/", views.daftar_petugas, name="daftar_petugas"),
    path("petugas/tambah/", views.tambah_petugas, name="tambah_petugas"),

    path("transaksi/", views.daftar_transaksi, name="daftar_transaksi"),
    path("transaksi/tambah/", views.tambah_transaksi, name="tambah_transaksi"),
    path("transaksi/selesai/<int:id>/", views.selesai_transaksi, name="selesai_transaksi"),
    path("transaksi/batal/<int:id>/", views.batalkan_transaksi, name="batalkan_transaksi"),

    path("pembayaran/", views.daftar_pembayaran, name="daftar_pembayaran"),
    path("pembayaran/tambah/", views.tambah_pembayaran, name="tambah_pembayaran"),
    path("pembayaran/verifikasi/<int:id>/", views.verifikasi_pembayaran, name="verifikasi_pembayaran"),
    path("pembayaran/mobil/<int:id>/", views.pembayaran_mobil, name="pembayaran_mobil"),

    path("denda/", views.daftar_denda, name="daftar_denda"),
    path("denda/tambah/", views.tambah_denda, name="tambah_denda"),

    path("perawatan/", views.daftar_perawatan, name="daftar_perawatan"),
    path("perawatan/tambah/", views.tambah_perawatan, name="tambah_perawatan"),
    path("perawatan/selesai/<int:id>/", views.selesai_perawatan, name="selesai_perawatan"),

    path("transaksi/kembali/<int:id>/", views.verifikasi_pengembalian, name="verifikasi_pengembalian"),
    path("transaksi/denda/<int:id>/", views.tambah_denda_transaksi, name="tambah_denda_transaksi"),

    path("denda/verifikasi/<int:id>/", views.verifikasi_denda, name="verifikasi_denda"),

    path("pesanan/", views.pesanan_user, name="pesanan_user"),
    path("pesanan/denda/bayar/<int:id>/", views.bayar_denda_user, name="bayar_denda_user"),
    
    path("riwayat/", views.riwayat_pemesanan, name="riwayat_pemesanan"),
]