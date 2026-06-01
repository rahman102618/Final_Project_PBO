from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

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


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=False)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


class DaerahForm(forms.ModelForm):
    mobil = forms.ModelMultipleChoiceField(
        queryset=Mobil.objects.all().order_by("nama_mobil"),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Mobil di daerah ini"
    )

    class Meta:
        model = Daerah
        fields = ["nama_daerah", "mobil"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            self.fields["mobil"].initial = Mobil.objects.filter(daerah=self.instance)

    def save(self, commit=True):
        daerah = super().save(commit=commit)

        if commit:
            mobil_dipilih = self.cleaned_data.get("mobil")

            Mobil.objects.filter(daerah=daerah).exclude(
                id__in=mobil_dipilih.values_list("id", flat=True)
            ).update()

            for mobil in Mobil.objects.all():
                if mobil in mobil_dipilih:
                    mobil.daerah.add(daerah)
                else:
                    mobil.daerah.remove(daerah)

        return daerah


class AdminProfileForm(forms.ModelForm):
    class Meta:
        model = AdminProfile
        fields = "__all__"


class PetugasForm(forms.ModelForm):
    class Meta:
        model = Petugas
        fields = ["user", "nama_petugas", "shift_kerja"]

        widgets = {
            "shift_kerja": forms.Select(choices=[
                ("Pagi", "Pagi"),
                ("Siang", "Siang"),
                ("Malam", "Malam"),
            ])
        }


class PelangganForm(forms.ModelForm):
    class Meta:
        model = Pelanggan
        fields = ["user", "nama", "alamat", "no_hp"]

        widgets = {
            "alamat": forms.Textarea(attrs={"rows": 3}),
        }


class MobilForm(forms.ModelForm):
    class Meta:
        model = Mobil
        fields = [
            "nama_mobil",
            "merk",
            "tipe",
            "tahun",
            "warna",
            "harga_per_hari",
            "manual_price",
            "matic_price",
            "kursi",
            "bagasi",
            "bensin",
            "status_mobil",
        ]

class RentalForm(forms.ModelForm):
    class Meta:
        model = Rental
        fields = "__all__"

        widgets = {
            "tanggal_rental": forms.DateInput(attrs={"type": "date"}),
            "tanggal_kembali": forms.DateInput(attrs={"type": "date"}),
            "jam_jemput": forms.TimeInput(attrs={"type": "time"}),
            "alamat_jemput": forms.Textarea(attrs={"rows": 3}),
            "catatan": forms.Textarea(attrs={"rows": 3}),
        }


class PembayaranForm(forms.ModelForm):
    class Meta:
        model = Pembayaran
        fields = "__all__"

        widgets = {
            "tanggal_bayar": forms.DateInput(attrs={"type": "date"}),
        }


class DendaForm(forms.ModelForm):
    class Meta:
        model = Denda
        fields = ["pelanggan", "rental", "jenis_denda", "jumlah_denda", "keterangan"]

        labels = {
            "pelanggan": "User / Pelanggan Tujuan",
            "rental": "Transaksi / Rental",
            "jenis_denda": "Jenis Denda",
            "jumlah_denda": "Jumlah Denda",
            "keterangan": "Keterangan Admin",
        }

        widgets = {
            "keterangan": forms.Textarea(attrs={"rows": 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        pelanggan = cleaned_data.get("pelanggan")
        rental = cleaned_data.get("rental")

        if not pelanggan and not rental:
            raise forms.ValidationError(
                "Pilih user/pelanggan tujuan atau pilih transaksi rental."
            )

        return cleaned_data


class PerawatanForm(forms.ModelForm):
    class Meta:
        model = Perawatan
        fields = "__all__"

        widgets = {
            "tanggal_servis": forms.DateInput(attrs={"type": "date"}),
            "keterangan": forms.Textarea(attrs={"rows": 3}),
        }