"""Unit test suite untuk modul penyewaan kostum tari tradisional."""

from unittest.mock import patch

import pytest
import requests

from src.sewa_kostum import cek_ketersediaan_gudang, hitung_denda_keterlambatan


@pytest.mark.parametrize(
    "hari, tarif, ekspektasi",
    [
        (0, 50000, 0),
        (1, 50000, 50000),
        (3, 50000, 150000),
        (4, 50000, 225000),
        (365, 10000, 3675000),
    ],
)
def test_hitung_denda_normal(hari, tarif, ekspektasi):
    assert hitung_denda_keterlambatan(hari, tarif) == ekspektasi


@pytest.mark.parametrize(
    "hari_salah, tarif_salah",
    [
        (True, 50000),
        (2, False),
        ("2", 50000),
        (2, "50000"),
        (None, 50000),
    ],
)
def test_hitung_denda_tipe_invalid(hari_salah, tarif_salah):
    with pytest.raises(TypeError):
        hitung_denda_keterlambatan(hari_salah, tarif_salah)


@pytest.mark.parametrize(
    "hari_ekstrem, tarif_ekstrem",
    [
        (-1, 50000),
        (366, 50000),
        (2, -10000),
    ],
)
def test_hitung_denda_batas_invalid(hari_ekstrem, tarif_ekstrem):
    with pytest.raises(ValueError):
        hitung_denda_keterlambatan(hari_ekstrem, tarif_ekstrem)


@pytest.mark.parametrize("kode_invalid", [12345, None, ["KST-01"], True])
def test_cek_ketersediaan_tipe_salah(kode_invalid):
    with pytest.raises(TypeError):
        cek_ketersediaan_gudang(kode_invalid)


@pytest.mark.parametrize(
    "kode_berbahaya",
    [
        "",
        "   ",
        "AB",
        "K" * 21,
        "../../admin",
        "KST_01!",
    ],
)
def test_cek_ketersediaan_exploitation_safety(kode_berbahaya):
    with pytest.raises(ValueError):
        cek_ketersediaan_gudang(kode_berbahaya)


@patch("src.sewa_kostum.requests.get")
def test_cek_ketersediaan_stok_ada(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"tersedia": True}

    assert cek_ketersediaan_gudang("KST-TOPENG-01") is True
    mock_get.assert_called_once_with(
        "https://api.inventaris-malang.id/stok/KST-TOPENG-01", timeout=3
    )


@patch("src.sewa_kostum.requests.get")
def test_cek_ketersediaan_stok_habis(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = {"tersedia": False}

    assert cek_ketersediaan_gudang("KST-TOPENG-02") is False


@patch("src.sewa_kostum.requests.get")
def test_cek_ketersediaan_http_error(mock_get):
    mock_get.return_value.status_code = 404

    assert cek_ketersediaan_gudang("KST-TIDAK-ADA") is False


@patch("src.sewa_kostum.requests.get")
def test_cek_ketersediaan_gangguan_jaringan(mock_get):
    mock_get.side_effect = requests.RequestException("Koneksi terputus")

    assert cek_ketersediaan_gudang("KST-TOPENG-01") is False
