import streamlit as st
import pandas as pd
import datetime
import requests

APPS_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbzuteK4y0nFFbLZqSLaHuIEphUQGqxQOIcVUFpt5EeCddZ90Pvs754XOBlAW5rizP2bUA/exec"


def ambil_transaksi_dari_sheets():
    try:
        resp = requests.get(APPS_SCRIPT_URL, timeout=10)
        resp.raise_for_status()
        rows = resp.json()
        hasil = []
        for r in rows:
            if not r.get("nama") and not r.get("item"):
                continue
            jumlah_val = int(float(r.get("total") or 0))
            qty_val = r.get("jumlah") or 1
            item_val = r.get("item") or "Layanan"
            nama_val = r.get("nama") or "Pengunjung"
            hasil.append({
                "Tanggal": str(r.get("tanggal") or datetime.date.today()),
                "Keterangan": f"{nama_val} - {item_val} (x{qty_val})",
                "Kategori": "Pendapatan Usaha",
                "Jumlah (Rp)": jumlah_val
            })
        return hasil
    except Exception as e:
        st.warning(f"Gagal memuat data dari Google Sheets: {e}")
        return None


def render_admin_page():
    # ==========================================
    # 1. INISIALISASI SESSION STATE ADMIN
    # ==========================================
    if 'riwayat_transaksi' not in st.session_state:
        st.session_state.riwayat_transaksi = []

    if 'jurnal_umum' not in st.session_state:
        st.session_state.jurnal_umum = [
            {
                "tanggal": str(datetime.date.