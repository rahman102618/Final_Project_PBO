from datetime import datetime, timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import logout
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Sum, Q
from django.contrib import messages
from django.contrib.auth.decorators import login_required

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

from .forms import (
    RegisterForm,
    DaerahForm,
    AdminProfileForm,
    PetugasForm,
    PelangganForm,
    MobilForm,
    RentalForm,
    PembayaranForm,
    DendaForm,
    PerawatanForm
)

from .services import HitungBiayaService


def admin_required(user):
    return user.is_authenticated and user.is_staff


def home(request):
    daerah_id = request.GET.get("daerah")
    search = request.GET.get("q", "")

    daerah_list = Daerah.objects.all().order_by("nama_daerah")
    mobil_list = Mobil.objects.all().order_by("nama_mobil")

    selected_daerah = None

    if daerah_id:
        selected_daerah = get_object_or_404(Daerah, id=daerah_id)
        mobil_list = mobil_list.filter(daerah=selected_daerah)

    if search:
        mobil_list = mobil_list.filter(nama_mobil__icontains=search)

    # Kalau semua daerah, mobil dengan nama sama cukup tampil 1
    if not daerah_id:
        mobil_unik = {}
        for mobil in mobil_list:
            key = mobil.nama_mobil.lower()
            if key not in mobil_unik:
                mobil_unik[key] = mobil
        mobil_list = mobil_unik.values()

    context = {
        "daerah_list": daerah_list,
        "selected_daerah": selected_daerah,
        "daerah_id": daerah_id,
        "search": search,
        "mobil_list": mobil_list,

        "jumlah_mobil": Mobil.objects.count(),
        "mobil_tersedia": Mobil.objects.filter(status_mobil="Tersedia").count(),
        "jumlah_pelanggan": Pelanggan.objects.count(),
        "jumlah_transaksi": Rental.objects.count(),
        "jumlah_petugas": Petugas.objects.count(),
        "jumlah_pembayaran": Pembayaran.objects.count(),
        "jumlah_denda": Denda.objects.count(),
        "jumlah_perawatan": Perawatan.objects.count(),
    }

    return render(request, "rental/home.html", context)


def register_user(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Akun berhasil dibuat. Silakan login.")
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "rental/register.html", {
        "form": form,
        "judul": "Register User"
    })


def logout_user(request):
    logout(request)
    return redirect("home")


@user_passes_test(admin_required)
def daftar_daerah(request):
    daerah = Daerah.objects.all().order_by("nama_daerah")
    return render(request, "rental/daftar_daerah.html", {
        "daerah": daerah
    })


@user_passes_test(admin_required)
def tambah_daerah(request):
    if request.method == "POST":
        form = DaerahForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("daftar_daerah")
    else:
        form = DaerahForm()

    return render(request, "rental/form.html", {
        "form": form,
        "judul": "Tambah Daerah"
    })


@user_passes_test(admin_required)
def edit_daerah(request, id):
    daerah = get_object_or_404(Daerah, id=id)

    if request.method == "POST":
        form = DaerahForm(request.POST, instance=daerah)

        if form.is_valid():
            form.save()
            return redirect("daftar_daerah")
    else:
        form = DaerahForm(instance=daerah)

    return render(request, "rental/form.html", {
        "form": form,
        "judul": "Edit Daerah"
    })


@user_passes_test(admin_required)
def hapus_daerah(request, id):
    daerah = get_object_or_404(Daerah, id=id)
    daerah.delete()
    return redirect("daftar_daerah")


@user_passes_test(admin_required)
def daftar_mobil(request):
    mobil = Mobil.objects.all().order_by("-id")
    return render(request, "rental/daftar_mobil.html", {
        "mobil": mobil
    })


@user_passes_test(admin_required)
def tambah_mobil(request):
    if request.method == "POST":
        form = MobilForm(request.POST)

        if form.is_valid():
            mobil = form.save()

            # Jika saat tambah mobil langsung dipilih Perawatan
            if mobil.status_mobil == "Perawatan":
                Perawatan.objects.get_or_create(
                    mobil=mobil,
                    jenis_servis="Perawatan rutin",
                    defaults={
                        "biaya_servis": 0,
                        "keterangan": "Mobil masuk status perawatan dari data mobil.",
                    }
                )

            return redirect("daftar_mobil")
    else:
        form = MobilForm()

    return render(request, "rental/form.html", {
        "form": form,
        "judul": "Tambah Mobil"
    })

@user_passes_test(admin_required)
def edit_mobil(request, id):
    mobil = get_object_or_404(Mobil, id=id)

    if request.method == "POST":
        form = MobilForm(request.POST, instance=mobil)

        if form.is_valid():
            mobil = form.save(commit=False)

            if mobil.status_mobil == "Tersedia":
                mobil.status = True
            else:
                mobil.status = False

            mobil.save()
            form.save_m2m()

            if mobil.status_mobil == "Perawatan":
                Perawatan.objects.get_or_create(
                    mobil=mobil,
                    jenis_servis="Perawatan rutin",
                    defaults={
                        "biaya_servis": 0,
                        "keterangan": "Mobil masuk status perawatan dari data mobil.",
                    }
                )

            return redirect("daftar_mobil")
    else:
        form = MobilForm(instance=mobil)

    return render(request, "rental/form.html", {
        "form": form,
        "judul": "Edit Mobil"
    })

@user_passes_test(admin_required)
def hapus_mobil(request, id):
    mobil = get_object_or_404(Mobil, id=id)
    mobil.delete()
    return redirect("daftar_mobil")


def detail_mobil(request, id):
    mobil = get_object_or_404(Mobil, id=id)

    # ADMIN hanya melihat fitur/detail mobil, tidak bisa isi form pemesanan
    if request.user.is_authenticated and request.user.is_staff:
        return render(request, "rental/detail_mobil.html", {
            "mobil": mobil,
            "mode_admin": True
        })

    # USER tetap bisa isi form pemesanan manual
    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.error(request, "Silakan login terlebih dahulu untuk melakukan pemesanan.")
            return redirect("login")

        nama = request.POST.get("nama")
        no_hp = request.POST.get("no_hp")
        alamat = request.POST.get("alamat")
        tanggal_mulai = request.POST.get("tanggal_mulai")
        jam_jemput = request.POST.get("jam_jemput")
        transmisi = request.POST.get("transmisi")
        layanan = request.POST.get("layanan")
        lama_sewa = request.POST.get("lama_sewa")
        satuan_waktu = request.POST.get("satuan_waktu")
        catatan = request.POST.get("catatan")

        if (
            not nama or
            not no_hp or
            not alamat or
            not tanggal_mulai or
            not jam_jemput or
            not transmisi or
            not layanan or
            not lama_sewa or
            not satuan_waktu
        ):
            messages.error(request, "Semua data pemesanan wajib diisi.")
            return redirect("detail_mobil", id=mobil.id)

        try:
            lama_sewa = int(lama_sewa)
        except ValueError:
            messages.error(request, "Lama sewa harus berupa angka.")
            return redirect("detail_mobil", id=mobil.id)

        if lama_sewa <= 0:
            messages.error(request, "Lama sewa minimal 1.")
            return redirect("detail_mobil", id=mobil.id)

        request.session["booking"] = {
            "mobil_id": mobil.id,
            "nama": nama,
            "no_hp": no_hp,
            "alamat": alamat,
            "tanggal_mulai": tanggal_mulai,
            "jam_jemput": jam_jemput,
            "transmisi": transmisi,
            "layanan": layanan,
            "lama_sewa": lama_sewa,
            "satuan_waktu": satuan_waktu,
            "catatan": catatan or "-",
        }

        return redirect("pembayaran_mobil", id=mobil.id)

    return render(request, "rental/detail_mobil.html", {
        "mobil": mobil,
        "mode_admin": False
    })


def pembayaran_mobil(request, id):
    mobil = get_object_or_404(Mobil, id=id)
    booking = request.session.get("booking")

    if not booking:
        messages.error(request, "Data booking tidak ditemukan. Silakan isi form pemesanan lagi.")
        return redirect("detail_mobil", id=mobil.id)

    hitung = HitungBiayaService.hitung_total(
        mobil=mobil,
        transmisi=booking["transmisi"],
        layanan=booking["layanan"],
        lama_sewa=booking["lama_sewa"],
        satuan_waktu=booking["satuan_waktu"],
    )

    tanggal_rental = datetime.strptime(
        booking["tanggal_mulai"],
        "%Y-%m-%d"
    ).date()

    tanggal_kembali = tanggal_rental + timedelta(
        days=hitung["durasi_hitung"]
    )

    context = {
        "berhasil": False,

        "mobil": mobil,
        "nama": booking["nama"],
        "no_hp": booking["no_hp"],
        "alamat": booking["alamat"],

        "layanan": booking["layanan"],
        "transmisi": booking["transmisi"],
        "tanggal_mulai": tanggal_rental,
        "tanggal_kembali": tanggal_kembali,
        "jam_jemput": booking["jam_jemput"],

        "lama_sewa": booking["lama_sewa"],
        "satuan_waktu": booking["satuan_waktu"],
        "catatan": booking["catatan"],

        "harga_dasar": hitung["harga_dasar"],
        "durasi_hitung": hitung["durasi_hitung"],
        "biaya_driver": hitung["biaya_driver"],
        "total_biaya": hitung["total_biaya"],
    }

    if request.method == "POST":
        pelanggan = Pelanggan.objects.create(
            user=request.user if request.user.is_authenticated else None,
            nama=booking["nama"],
            alamat=booking["alamat"],
            no_hp=booking["no_hp"],
        )

        rental = Rental.objects.create(
            pelanggan=pelanggan,
            mobil=mobil,
            tanggal_rental=tanggal_rental,
            tanggal_kembali=tanggal_kembali,
            jam_jemput=booking["jam_jemput"],
            layanan=booking["layanan"],
            transmisi=booking["transmisi"],
            alamat_jemput=booking["alamat"],
            catatan=booking["catatan"],
            lama_sewa=booking["lama_sewa"],
            satuan_waktu=booking["satuan_waktu"],
            total_biaya=hitung["total_biaya"],
            status_rental="Diproses",
        )

        pembayaran_obj = Pembayaran.objects.create(
            pelanggan=pelanggan,
            rental=rental,
            metode_pembayaran="QRIS",
            total_pembayaran=hitung["total_biaya"],
            status_pembayaran="Sudah Dibayar",
        )

        mobil.disewa()

        if "booking" in request.session:
            del request.session["booking"]

        context.update({
            "berhasil": True,
            "pembayaran_obj": pembayaran_obj,
            "rental": rental,
            "pelanggan": pelanggan,

            "nama": pelanggan.nama,
            "no_hp": pelanggan.no_hp,
            "alamat": pelanggan.alamat,
        })

        return render(request, "rental/pembayaran.html", context)

    return render(request, "rental/pembayaran.html", context)


@user_passes_test(admin_required)
def daftar_pelanggan(request):
    pelanggan = Pelanggan.objects.all().order_by("-id")
    return render(request, "rental/daftar_pelanggan.html", {
        "pelanggan": pelanggan
    })


@user_passes_test(admin_required)
def tambah_pelanggan(request):
    if request.method == "POST":
        form = PelangganForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("daftar_pelanggan")
    else:
        form = PelangganForm()

    return render(request, "rental/form.html", {
        "form": form,
        "judul": "Tambah Pelanggan"
    })


@user_passes_test(admin_required)
def daftar_petugas(request):
    petugas = Petugas.objects.all().order_by("-id")
    return render(request, "rental/daftar_petugas.html", {
        "petugas": petugas
    })


@user_passes_test(admin_required)
def tambah_petugas(request):
    if request.method == "POST":
        form = PetugasForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("daftar_petugas")
    else:
        form = PetugasForm()

    return render(request, "rental/form.html", {
        "form": form,
        "judul": "Tambah Petugas"
    })


@user_passes_test(admin_required)
def daftar_transaksi(request):
    transaksi = Rental.objects.all().order_by("-id")
    total_pendapatan = Rental.objects.aggregate(total=Sum("total_biaya"))["total"] or 0

    return render(request, "rental/daftar_transaksi.html", {
        "transaksi": transaksi,
        "total_pendapatan": total_pendapatan
    })


@user_passes_test(admin_required)
def tambah_transaksi(request):
    if request.method == "POST":
        form = RentalForm(request.POST)

        if form.is_valid():
            transaksi = form.save(commit=False)
            transaksi.hitung_biaya()
            transaksi.save()
            transaksi.mobil.disewa()
            return redirect("daftar_transaksi")
    else:
        form = RentalForm()
        form.fields["mobil"].queryset = Mobil.objects.filter(status_mobil="Tersedia")

    return render(request, "rental/form.html", {
        "form": form,
        "judul": "Tambah Transaksi"
    })


@user_passes_test(admin_required)
def selesai_transaksi(request, id):
    transaksi = get_object_or_404(Rental, id=id)
    transaksi.selesai_rental()
    return redirect("daftar_transaksi")


@user_passes_test(admin_required)
def batalkan_transaksi(request, id):
    transaksi = get_object_or_404(Rental, id=id)
    transaksi.batalkan_rental()
    return redirect("daftar_transaksi")


@user_passes_test(admin_required)
def daftar_pembayaran(request):
    pembayaran = Pembayaran.objects.all().order_by("-id")
    return render(request, "rental/daftar_pembayaran.html", {
        "pembayaran": pembayaran
    })


@user_passes_test(admin_required)
def tambah_pembayaran(request):
    if request.method == "POST":
        form = PembayaranForm(request.POST)

        if form.is_valid():
            pembayaran = form.save()
            pembayaran.bayar()
            return redirect("daftar_pembayaran")
    else:
        form = PembayaranForm()

    return render(request, "rental/form.html", {
        "form": form,
        "judul": "Tambah Pembayaran"
    })


@user_passes_test(admin_required)
def verifikasi_pembayaran(request, id):
    pembayaran = get_object_or_404(Pembayaran, id=id)
    pembayaran.verifikasi_pembayaran()
    return redirect("daftar_pembayaran")


@user_passes_test(admin_required)
def daftar_denda(request):
    denda = Denda.objects.all().order_by("-id")
    return render(request, "rental/daftar_denda.html", {
        "denda": denda
    })


@user_passes_test(admin_required)
def tambah_denda(request):
    if request.method == "POST":
        form = DendaForm(request.POST)

        if form.is_valid():
            denda = form.save(commit=False)

            if denda.rental and not denda.pelanggan:
                denda.pelanggan = denda.rental.pelanggan

            denda.status_denda = "Belum Dibayar"
            denda.save()

            messages.success(request, "Denda berhasil dikirim ke user.")
            return redirect("daftar_denda")
    else:
        form = DendaForm()

    return render(request, "rental/form.html", {
        "form": form,
        "judul": "Tambah Denda"
    })


@user_passes_test(admin_required)
def daftar_perawatan(request):
    perawatan_proses = Perawatan.objects.filter(
        status_perawatan="Proses"
    ).order_by("-id")

    perawatan = Perawatan.objects.all().order_by("-id")

    return render(request, "rental/daftar_perawatan.html", {
        "perawatan_proses": perawatan_proses,
        "perawatan": perawatan
    })


@user_passes_test(admin_required)
def tambah_perawatan(request):
    if request.method == "POST":
        form = PerawatanForm(request.POST)

        if form.is_valid():
            perawatan = form.save()
            perawatan.tambah_riwayat()
            return redirect("daftar_perawatan")
    else:
        form = PerawatanForm()

    return render(request, "rental/form.html", {
        "form": form,
        "judul": "Tambah Perawatan"
    })

@user_passes_test(admin_required)
def selesai_perawatan(request, id):
    perawatan = get_object_or_404(Perawatan, id=id)
    perawatan.selesai_perawatan()
    messages.success(request, "Perawatan selesai. Status mobil kembali tersedia.")
    return redirect("daftar_perawatan")


@user_passes_test(admin_required)
def verifikasi_pengembalian(request, id):
    transaksi = get_object_or_404(Rental, id=id)
    transaksi.verifikasi_pengembalian()
    messages.success(request, "Pengembalian mobil berhasil diverifikasi.")
    return redirect("daftar_transaksi")


@user_passes_test(admin_required)
def tambah_denda_transaksi(request, id):
    transaksi = get_object_or_404(Rental, id=id)

    if request.method == "POST":
        form = DendaForm(request.POST)

        if form.is_valid():
            denda = form.save(commit=False)
            denda.rental = transaksi
            denda.pelanggan = transaksi.pelanggan
            denda.status_denda = "Belum Dibayar"
            denda.save()

            messages.success(request, "Denda berhasil ditambahkan ke user.")
            return redirect("daftar_denda")
    else:
        form = DendaForm(initial={
            "pelanggan": transaksi.pelanggan,
            "rental": transaksi,
        })

    return render(request, "rental/form.html", {
        "form": form,
        "judul": f"Tambah Denda - {transaksi.pelanggan.nama}"
    })


@user_passes_test(admin_required)
def verifikasi_denda(request, id):
    denda = get_object_or_404(Denda, id=id)

    if denda.status_denda != "Sudah Terbayar":
        messages.error(request, "Denda belum dikonfirmasi dibayar oleh user.")
        return redirect("daftar_denda")

    denda.verifikasi_pembayaran_denda()
    messages.success(request, "Pembayaran denda berhasil diverifikasi admin.")
    return redirect("daftar_denda")


@login_required
def pesanan_user(request):
    pelanggan_user = Pelanggan.objects.filter(user=request.user)

    pesanan = Rental.objects.filter(
        pelanggan__in=pelanggan_user
    ).order_by("-id")

    denda_user = Denda.objects.filter(
        Q(pelanggan__in=pelanggan_user) |
        Q(rental__pelanggan__in=pelanggan_user),
        status_denda="Belum Dibayar"
    ).order_by("-id")

    riwayat_denda = Denda.objects.filter(
        Q(pelanggan__in=pelanggan_user) |
        Q(rental__pelanggan__in=pelanggan_user)
    ).exclude(
        status_denda="Belum Dibayar"
    ).order_by("-id")

    return render(request, "rental/pesanan.html", {
        "pesanan": pesanan,
        "denda_user": denda_user,
        "riwayat_denda": riwayat_denda
    })


@login_required
def bayar_denda_user(request, id):
    pelanggan_user = Pelanggan.objects.filter(user=request.user)

    denda = get_object_or_404(
        Denda.objects.filter(
            Q(pelanggan__in=pelanggan_user) |
            Q(rental__pelanggan__in=pelanggan_user),
            status_denda="Belum Dibayar"
        ),
        id=id
    )

    if request.method == "POST":
        denda.konfirmasi_user_sudah_bayar()
        messages.success(
            request,
            "Pembayaran denda berhasil dikonfirmasi. Menunggu verifikasi admin."
        )
        return redirect("pesanan_user")

    return render(request, "rental/denda_bayar.html", {
        "denda": denda
    })

@user_passes_test(admin_required)
def riwayat_pemesanan(request):
    riwayat = Rental.objects.all().order_by("-id")

    total_pemesanan = riwayat.count()

    total_selesai = Rental.objects.filter(
        status_rental__in=["Selesai", "Dikembalikan"]
    ).count()

    total_dibatalkan = Rental.objects.filter(
        status_rental="Dibatalkan"
    ).count()

    total_pendapatan = Rental.objects.filter(
        status_rental__in=["Selesai", "Dikembalikan"]
    ).aggregate(total=Sum("total_biaya"))["total"] or 0

    return render(request, "rental/riwayat_pemesanan.html", {
        "riwayat": riwayat,
        "total_pemesanan": total_pemesanan,
        "total_selesai": total_selesai,
        "total_dibatalkan": total_dibatalkan,
        "total_pendapatan": total_pendapatan,
    })