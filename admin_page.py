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
                "tanggal": str(datetime.date.today()),
                "keterangan": "Setoran Modal Awal Desa Wisata",
                "lines": [
                    {"akun": "Kas", "debit": 50000000, "kredit": 0},
                    {"akun": "Modal Disetor", "debit": 0, "kredit": 50000000}
                ]
            }
        ]

    if 'harga_produk' not in st.session_state:
        st.session_state.harga_produk = {
            "Tiket Masuk Biasa": 35000,
            "Tiket Masuk Terusan": 75000,
            "Flying Fox": 40000,
            "Sewa ATV": 100000,
            "Sky Bridge": 25000,
            "Sewa Kendaraan": 200000,
            "Pine Valley Glamping": 500000,
            "Nusantara Wooden Villa": 1200000,
            "Tour Guide Lokal": 150000
        }

    if 'admin_menu' not in st.session_state:
        st.session_state.admin_menu = "📊 Rekap Transaksi"

    if 'last_synced_trx_count' not in st.session_state:
        st.session_state.last_synced_trx_count = 0

    # Ambil data transaksi terbaru dari Google Sheets
    data_cloud = ambil_transaksi_dari_sheets()
    if data_cloud is not None:
        non_usaha = [
            trx for trx in st.session_state.riwayat_transaksi
            if trx.get("Kategori") != "Pendapatan Usaha"
        ]
        st.session_state.riwayat_transaksi = data_cloud + non_usaha
        if st.session_state.last_synced_trx_count > len(st.session_state.riwayat_transaksi):
            st.session_state.last_synced_trx_count = 0

    # Sinkronisasi otomatis pesanan tamu ke Jurnal Umum jika ada transaksi baru
    if len(st.session_state.riwayat_transaksi) > st.session_state.last_synced_trx_count:
        for trx in st.session_state.riwayat_transaksi[st.session_state.last_synced_trx_count:]:
            if trx.get("Kategori") == "Pendapatan Usaha":
                st.session_state.jurnal_umum.append({
                    "tanggal": trx["Tanggal"],
                    "keterangan": f"Pendapatan dari {trx['Keterangan']}",
                    "lines": [
                        {"akun": "Kas", "debit": trx["Jumlah (Rp)"], "kredit": 0},
                        {"akun": "Pendapatan Usaha", "debit": 0, "kredit": trx["Jumlah (Rp)"]}
                    ]
                })
        st.session_state.last_synced_trx_count = len(st.session_state.riwayat_transaksi)

    # ==========================================
    # 2. SIDEBAR NAVIGATION ADMIN
    # ==========================================
    st.sidebar.title("🛠️ Panel Admin Resort")
    st.sidebar.write("Kelola operasional & keuangan")

    menu_list = [
        "📊 Rekap Transaksi",
        "📖 Jurnal Umum",
        "📈 Laporan Keuangan",
        "⚙️ Ubah Harga & Produk"
    ]

    if st.session_state.admin_menu not in menu_list:
        st.session_state.admin_menu = menu_list[0]

    menu = st.sidebar.radio("Menu Admin:", menu_list, index=menu_list.index(st.session_state.admin_menu))
    st.session_state.admin_menu = menu

    st.sidebar.markdown("---")
    if st.sidebar.button("🚪 Keluar / Ganti Peran", use_container_width=True):
        st.session_state.role = None
        st.rerun()

    # ==========================================
    # 3. KONTEN MASING-MASING MENU ADMIN
    # ==========================================

    # --- BAGIAN 1: REKAP TRANSAKSI ---
    if menu == "📊 Rekap Transaksi":
        st.title("📊 Rekap Transaksi Pesanan Masuk")
        st.write("Daftar seluruh pesanan dan pemasukan yang berhasil diselesaikan oleh pengunjung.")

        if len(st.session_state.riwayat_transaksi) == 0:
            st.info("Belum ada transaksi pesanan yang masuk.")
        else:
            df_trx = pd.DataFrame(st.session_state.riwayat_transaksi)
            st.dataframe(df_trx, use_container_width=True)

            total_pendapatan = df_trx[df_trx["Kategori"] == "Pendapatan Usaha"]["Jumlah (Rp)"].sum()
            st.metric("Total Pendapatan Masuk", f"Rp {total_pendapatan:,.0f}".replace(",", "."))

    # --- BAGIAN 2: JURNAL UMUM (SISTEM PENCATATAN GANDA / DOUBLE-ENTRY) ---
    elif menu == "📖 Jurnal Umum":
        st.title("📖 Jurnal Umum Akuntansi (Pencatatan Ganda)")
        st.write("Sistem pencatatan ganda (*Double-Entry*): Setiap transaksi memiliki sisi **Debit** dan **Kredit** yang seimbang.")

        with st.expander("➕ Tambah Transaksi Manual ke Jurnal Umum"):
            with st.form("form_jurnal_double_entry"):
                tgl_jurnal = st.date_input("Tanggal Transaksi", value=datetime.date.today())
                ket_jurnal = st.text_input("Keterangan / Memo (Cth: Pembelian Perlengkapan Kebun, Bayar Listrik)")

                col_f1, col_f2 = st.columns(2)
                with col_f1:
                    akun_debit = st.selectbox("Akun yang Didebit (Debit)", [
                        "Beban Operasional / Gaji",
                        "Beban Perawatan Fasilitas",
                        "Perlengkapan Kantor / Wisata",
                        "Kas",
                        "Prive Pemilik"
                    ])
                with col_f2:
                    akun_kredit = st.selectbox("Akun yang Dikredit (Kredit)", [
                        "Kas",
                        "Utang Usaha",
                        "Pendapatan Lain-lain",
                        "Modal Disetor"
                    ])

                jumlah_transaksi = st.number_input("Jumlah (Rp)", min_value=0, step=10000, value=150000)

                submit_jurnal = st.form_submit_button("Simpan Jurnal Ganda", type="primary")
                if submit_jurnal:
                    if not ket_jurnal.strip():
                        st.error("Keterangan wajib diisi!")
                    elif jumlah_transaksi <= 0:
                        st.error("Jumlah harus lebih besar dari 0!")
                    else:
                        st.session_state.jurnal_umum.append({
                            "tanggal": str(tgl_jurnal),
                            "keterangan": ket_jurnal,
                            "lines": [
                                {"akun": akun_debit, "debit": jumlah_transaksi, "kredit": 0},
                                {"akun": f"    {akun_kredit}", "debit": 0, "kredit": jumlah_transaksi}
                            ]
                        })

                        kat_laporan = "Pengeluaran Operasional" if "Beban" in akun_debit or "Perlengkapan" in akun_debit else "Pendapatan Lain-lain"
                        st.session_state.riwayat_transaksi.append({
                            "Tanggal": str(tgl_jurnal),
                            "Keterangan": ket_jurnal,
                            "Kategori": kat_laporan,
                            "Jumlah (Rp)": jumlah_transaksi
                        })

                        st.success("✅ Berhasil mencatat jurnal ganda!")
                        st.rerun()

        st.markdown("---")
        st.subheader("Daftar Jurnal Umum")

        if len(st.session_state.jurnal_umum) == 0:
            st.info("Belum ada data di jurnal umum.")
        else:
            flattened_rows = []
            for entry in st.session_state.jurnal_umum:
                flattened_rows.append({
                    "Tanggal": entry["tanggal"],
                    "Keterangan / Akun": f"📌 {entry['keterangan']}",
                    "Debit (Rp)": "",
                    "Kredit (Rp)": ""
                })
                for line in entry["lines"]:
                    deb_val = f"Rp {line['debit']:,.0f}".replace(",", ".") if line['debit'] > 0 else "-"
                    kre_val = f"Rp {line['kredit']:,.0f}".replace(",", ".") if line['kredit'] > 0 else "-"
                    flattened_rows.append({
                        "Tanggal": "",
                        "Keterangan / Akun": f"&nbsp;&nbsp;&nbsp;&nbsp;{line['akun']}",
                        "Debit (Rp)": deb_val,
                        "Kredit (Rp)": kre_val
                    })
                flattened_rows.append({"Tanggal": "", "Keterangan / Akun": "---", "Debit (Rp)": "", "Kredit (Rp)": ""})

            df_display_jurnal = pd.DataFrame(flattened_rows)
            st.markdown(df_display_jurnal.to_html(escape=False, index=False), unsafe_allow_html=True)

    # --- BAGIAN 3: LAPORAN KEUANGAN SEDERHANA ---
    elif menu == "📈 Laporan Keuangan":
        st.title("📈 Laporan Keuangan Sederhana")
        st.write("Ringkasan performa keuangan dan laba/rugi resort Nusantara Highland.")

        if len(st.session_state.riwayat_transaksi) == 0:
            st.info("Belum ada data transaksi untuk dihitung dalam laporan keuangan.")
        else:
            df_lap = pd.DataFrame(st.session_state.riwayat_transaksi)

            pendapatan = df_lap[df_lap["Kategori"].isin(["Pendapatan Usaha", "Pendapatan Lain-lain"])]["Jumlah (Rp)"].sum()
            pengeluaran = df_lap[df_lap["Kategori"].isin(["Pengeluaran Operasional", "Biaya Perawatan Fasilitas"])]["Jumlah (Rp)"].sum()
            laba_bersih = pendapatan - pengeluaran

            col1, col2, col3 = st.columns(3)
            col1.metric("Total Pendapatan", f"Rp {pendapatan:,.0f}".replace(",", "."))
            col2.metric("Total Pengeluaran", f"Rp {pengeluaran:,.0f}".replace(",", "."))
            col3.metric("Laba Bersih", f"Rp {laba_bersih:,.0f}".replace(",", "."))

            st.markdown("---")
            st.subheader("Ringkasan per Kategori")
            summary_kat = df_lap.groupby("Kategori")["Jumlah (Rp)"].sum().reset_index()
            st.dataframe(summary_kat, use_container_width=True)

    # --- BAGIAN 4: UBAH HARGA & PRODUK ---
    elif menu == "⚙️ Ubah Harga & Produk":
        st.title("⚙️ Pengaturan Harga & Layanan")
        st.write("Sesuaikan tarif harga tiket, wahana, dan akomodasi penginapan resort di sini.")

        with st.form("form_pengaturan_harga"):
            temp_prices = {}
            for item, harga_saat_ini in st.session_state.harga_produk.items():
                temp_prices[item] = st.number_input(
                    f"Harga {item} (Rp)",
                    min_value=0,
                    step=5000,
                    value=int(harga_saat_ini)
                )

            simpan_harga = st.form_submit_button("💾 Simpan Perubahan Harga", type="primary")
            if simpan_harga:
                st.session_state.harga_produk = temp_prices
                st.success("🎉 Harga layanan dan produk berhasil diperbarui!")