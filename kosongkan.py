"""Kosongkan semua transaksi Lele Segar tanpa mengubah app.py.

Simpan di folder yang sama dengan app.py, tutup Streamlit, lalu jalankan:
    python kosongkan.py
Data master (supplier, pelanggan, barang) dan daftar akun tetap ada.
"""
import json
import os
import shutil
import tomllib
from datetime import datetime

from supabase import create_client

FOLDER = os.path.dirname(os.path.abspath(__file__))
LOKAL = os.path.join(FOLDER, "data_lokal")

TABEL_SUPABASE = ["journal_lines", "journals", "purchases", "sales", "stock_moves", "equipment"]
BERKAS_KOSONGKAN = {
    "cycles": [], "fish_deaths": [], "down_payments": [], "periods": [], "activity_log": [],
    "ekstra_purchases": {}, "ekstra_sales": {}, "ekstra_journal_lines": {},
}


def baca_kunci():
    for p in (os.path.join(FOLDER, "kunci.toml"),
              os.path.join(FOLDER, ".streamlit", "secrets.toml")):
        if os.path.exists(p):
            with open(p, "rb") as f:
                cfg = tomllib.load(f)
            if cfg.get("SUPABASE_URL") and cfg.get("SUPABASE_KEY"):
                print(f"Kunci dibaca dari: {p}")
                return str(cfg["SUPABASE_URL"]).split("/rest/v1")[0].rstrip("/"), str(cfg["SUPABASE_KEY"])
    raise SystemExit("SUPABASE_URL / SUPABASE_KEY tidak ditemukan di kunci.toml atau .streamlit/secrets.toml")


def jumlah(db, nama):
    r = db.table(nama).select("id", count="exact").limit(1).execute()
    return r.count if r.count is not None else len(r.data or [])


def main():
    print(f"Folder aplikasi: {FOLDER}")
    if input('Ketik "KOSONGKAN" untuk lanjut: ').strip() != "KOSONGKAN":
        print("Dibatalkan.")
        return

    if os.path.isdir(LOKAL):
        tujuan = os.path.join(FOLDER, f"data_lokal_cadangan_{datetime.now():%Y%m%d_%H%M%S}")
        shutil.copytree(LOKAL, tujuan)
        print(f"Cadangan lokal: {tujuan}")

    url, key = baca_kunci()
    print(f"Supabase: {url}")
    db = create_client(url, key)

    gagal = []
    for nama in TABEL_SUPABASE:
        sebelum = jumlah(db, nama)
        db.table(nama).delete().gte("id", 0).execute()
        sesudah = jumlah(db, nama)
        status = "OK" if sesudah == 0 else "GAGAL (kemungkinan diblokir izin/RLS)"
        print(f"  {nama}: {sebelum} -> {sesudah}  {status}")
        if sesudah:
            gagal.append(nama)

    os.makedirs(LOKAL, exist_ok=True)
    for nama, isi in BERKAS_KOSONGKAN.items():
        with open(os.path.join(LOKAL, nama + ".json"), "w", encoding="utf-8") as f:
            json.dump(isi, f)
    print("Berkas lokal dikosongkan.")

    if gagal:
        print("\nTABEL BERIKUT MASIH BERISI:", ", ".join(gagal))
        print("Kunci yang dipakai tidak boleh menghapus. Lihat penjelasan di chat.")
    else:
        print("\nSelesai. Jalankan: streamlit run app.py lalu tekan F5 di browser.")


if __name__ == "__main__":
    main()
