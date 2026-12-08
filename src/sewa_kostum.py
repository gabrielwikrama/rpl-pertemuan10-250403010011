"""Modul layanan penyewaan kostum tari tradisional."""

import requests

MAX_HARI_TERLAMBAT = 365
PENALTI_TETAP = 25000


def hitung_denda_keterlambatan(hari_terlambat: int, tarif_harian: int) -> int:
    """Menghitung denda keterlambatan pengembalian kostum tari."""
    if isinstance(hari_terlambat, bool) or not isinstance(hari_terlambat, int):
        raise TypeError("Hari terlambat harus berupa bilangan bulat (int).")
    if isinstance(tarif_harian, bool) or not isinstance(tarif_harian, int):
        raise TypeError("Tarif harian harus berupa bilangan bulat (int).")

    if hari_terlambat < 0 or hari_terlambat > MAX_HARI_TERLAMBAT:
        raise ValueError(
            f"Hari terlambat harus antara 0 hingga {MAX_HARI_TERLAMBAT} hari."
        )
    if tarif_harian < 0:
        raise ValueError("Tarif harian tidak boleh bernilai negatif.")

    if hari_terlambat == 0:
        return 0
    if hari_terlambat <= 3:
        return hari_terlambat * tarif_harian
    return (hari_terlambat * tarif_harian) + PENALTI_TETAP


def cek_ketersediaan_gudang(kode_kostum: str) -> bool:
    """Memeriksa ketersediaan stok kostum di API inventaris gudang."""
    if not isinstance(kode_kostum, str):
        raise TypeError("Kode kostum harus berupa teks (str).")

    kode_bersih = kode_kostum.strip()
    if not (3 <= len(kode_bersih) <= 20):
        raise ValueError("Panjang kode kostum harus antara 3 hingga 20 karakter.")
    if not kode_bersih.replace("-", "").isalnum():
        raise ValueError(
            "Kode kostum hanya boleh berisi huruf, angka, atau tanda hubung (-)."
        )

    url = f"https://api.inventaris-malang.id/stok/{kode_bersih}"

    try:
        respon = requests.get(url, timeout=3)
        if respon.status_code == 200:
            data = respon.json()
            return bool(data.get("tersedia") is True)
        return False
    except requests.RequestException:
        return False
