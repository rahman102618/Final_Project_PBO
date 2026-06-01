from decimal import Decimal


class HitungBiayaService:
    DRIVER_PER_HARI = Decimal("150000")

    @staticmethod
    def durasi_ke_hari(lama_sewa, satuan_waktu):
        lama_sewa = int(lama_sewa)

        if satuan_waktu == "Minggu":
            return lama_sewa * 7

        if satuan_waktu == "Bulan":
            return lama_sewa * 30

        return lama_sewa

    @staticmethod
    def hitung_total(mobil, transmisi, layanan, lama_sewa, satuan_waktu):
        durasi_hari = HitungBiayaService.durasi_ke_hari(lama_sewa, satuan_waktu)

        if transmisi == "Matic":
            harga_dasar = mobil.matic_price
        else:
            harga_dasar = mobil.manual_price

        biaya_driver = Decimal("0")

        if layanan == "Dengan Pengemudi":
            biaya_driver = HitungBiayaService.DRIVER_PER_HARI * durasi_hari

        total = (harga_dasar * durasi_hari) + biaya_driver

        return {
            "harga_dasar": harga_dasar,
            "durasi_hitung": durasi_hari,
            "biaya_driver": biaya_driver,
            "total_biaya": total,
        }