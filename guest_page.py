import streamlit as st
import pandas as pd
import random
import datetime
import re
import requests

APPS_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbzuteK4y0nFFbLZqSLaHuIEphUQGqxQOIcVUFpt5EeCddZ90Pvs754XOBlAW5rizP2bUA/exec"


def _ekstrak_jumlah(detail_text: str) -> int:
    match = re.search(r"\(x(\d+)\)", detail_text or "")
    if match:
        return int(match.group(1))
    return 1


def kirim_transaksi_ke_sheets(payload: dict) -> tuple[bool, str]:
    try:
        res = requests.post(APPS_SCRIPT_URL, json=payload, timeout=20)
        res.raise_for_status()
        try:
            data = res.json()
            if isinstance(data, dict) and data.get("status") == "error":
                return False, data.get("message", "Gagal menyimpan ke Google Sheets.")
        except ValueError:
            pass
        return True, "Tersimpan ke Google Sheets"
    except Exception as exc:
        return False, str(exc)


def render_guest_page():
    # ==========================================
    # 1. INISIALISASI SESSION STATE KHUSUS GUEST
    # ==========================================
    if 'keranjang' not in st.session_state:
        st.session_state.keranjang = []
    if 'last_order' not in st.session_state:
        st.session_state.last_order = None
    if 'riwayat_transaksi' not in st.session_state:
        st.session_state.riwayat_transaksi = []
    if 'menunggu_pembayaran' not in st.session_state:
        st.session_state.menunggu_pembayaran = False
    if 'pembayaran_sukses' not in st.session_state:
        st.session_state.pembayaran_sukses = False
    if 'current_booking_code' not in st.session_state:
        st.session_state.current_booking_code = None

    jumlah_item = len(st.session_state.keranjang)

    # ==========================================
    # 2. SIDEBAR MENU PENGUNJUNG
    # ==========================================
    st.sidebar.title("🌲 Nusantara Highland")
    st.sidebar.write("Halo, Wisatawan!")

    menu = st.sidebar.selectbox("Menu Tamu:", [
        "🏠 Beranda & Info",
        "🎫 Tiket & Katalog Layanan",
        f"🛒 Keranjang Pesanan ({jumlah_item})",
        "🎟️ E-Ticket & Riwayat"
    ], key="sidebar_menu_guest")

    st.sidebar.markdown("---")
    if st.sidebar.button("🚪 Keluar / Ganti Peran", width="stretch"):
        st.session_state.role = None
        st.rerun()

    # ==========================================
    # 3. KONTEN MASING-MASING MENU
    # ==========================================

    # --- MENU 1: BERANDA & INFO ---
    if menu == "🏠 Beranda & Info":
        st.markdown("""
        <style>
        .slider-container {
            width: 100%;
            height: 420px;
            overflow: hidden;
            border-radius: 14px;
            position: relative;
            box-shadow: 0 6px 15px rgba(0,0,0,0.15);
            margin-bottom: 25px;
        }
        .slide-track {
            display: flex;
            width: 300%;
            animation: slideAnimation 3s infinite;
        }
        .slide {
            width: 33.333%;
            height: 420px;
        }
        .slide img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }
        @keyframes slideAnimation {
            0% { transform: translateX(0); }
            28% { transform: translateX(0); }
            33% { transform: translateX(-33.333%); }
            61% { transform: translateX(-33.333%); }
            66% { transform: translateX(-66.666%); }
            95% { transform: translateX(-66.666%); }
            100% { transform: translateX(0); }
        }
        </style>

        <div class="slider-container">
            <div class="slide-track">
                <div class="slide"><img src="https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=1200&q=80" alt="Resort"></div>
                <div class="slide"><img src="https://images.unsplash.com/photo-1510312305653-8ed496efae75?w=1200&q=80" alt="Glamping"></div>
                <div class="slide"><img src="https://images.unsplash.com/photo-1587061949409-02df41d5e562?w=1200&q=80" alt="Vila"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.title("🌿 Selamat Datang di Desa Wisata Nusantara Highland")
        st.markdown("""
        <div style="background-color: #EAF4EC; padding: 25px; border-radius: 12px; border: 1px solid #95D5B2; line-height: 1.6; color: #0D2818;">
            <p style="margin-bottom: 15px; font-size: 15px;">
            <b>Desa Wisata Nusantara Highland</b> merupakan kawasan pariwisata alam terpadu yang terletak di dataran tinggi pegunungan pinus yang sejuk dan asri. Nikmati keindahan alam hijau, udara segar, serta berbagai fasilitas ekowisata menarik yang dikelola langsung oleh masyarakat desa.
            </p>
            <p style="margin: 0; font-size: 15px;">
            Gunakan menu di sidebar untuk mulai memesan tiket masuk, mencoba wahana permainan seru, menyewa kendaraan, hingga memesan akomodasi penginapan dan tour guide lokal lengkap dengan tanggal reservasi Anda. Selamat berlibur!
            </p>
        </div>
        """, unsafe_allow_html=True)

    # --- MENU 2: TIKET & KATALOG LAYANAN ---
    elif menu == "🎫 Tiket & Katalog Layanan":
        st.title("🛍️ Katalog Layanan & Reservasi")
        st.write("Pilih kategori layanan dan tentukan tanggal kunjungan atau pemesanan Anda di bawah ini:")

        tab1, tab2, tab3 = st.tabs(["🎫 Tiket Masuk", "🎢 Wahana Permainan", "🚗 Penyewaan & Akomodasi"])

        # TAB 1: TIKET MASUK
        with tab1:
            st.subheader("Pilihan Tiket Masuk Desa Wisata")
            nama_tamu_tiket = st.text_input("Nama Pemesan Tiket:", key="nama_tiket")
            tgl_kunjungan_tiket = st.date_input("Tanggal Kunjungan:", value=datetime.date.today(), key="tgl_tiket")

            col_t1, col_t2 = st.columns(2)
            with col_t1:
                with st.container(border=True):
                    st.image("https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&q=80", width="stretch")
                    st.write("### 🎟️ Tiket Masuk Biasa")
                    st.write("Akses ke area wisata umum & hutan pinus.")
                    st.write("**Harga:** Rp 35.000 / orang")
                    jml_biasa = st.number_input("Jumlah Tiket Biasa:", min_value=0, value=0, key="jml_biasa")
                    if st.button("Tambah ke Keranjang", key="btn_biasa"):
                        if not nama_tamu_tiket.strip():
                            st.error("Mohon isi nama pemesan terlebih dahulu!")
                        elif jml_biasa > 0:
                            st.session_state.keranjang.append({
                                "Tipe": "Tiket Masuk",
                                "Detail": f"Tiket Masuk Biasa (x{jml_biasa}) | Tgl: {tgl_kunjungan_tiket}",
                                "Nama": nama_tamu_tiket,
                                "Subtotal": 35000 * jml_biasa
                            })
                            st.success("✅ Berhasil ditambahkan ke keranjang!")
                        else:
                            st.warning("Jumlah minimal 1.")

            with col_t2:
                with st.container(border=True):
                    st.image("https://images.unsplash.com/photo-1519681393784-d120267933ba?w=600&q=80", width="stretch")
                    st.write("### ⭐ Tiket Masuk Terusan")
                    st.write("Akses ke area wisata + Semua spot foto & fasilitas utama.")
                    st.write("**Harga:** Rp 75.000 / orang")
                    jml_terusan = st.number_input("Jumlah Tiket Terusan:", min_value=0, value=0, key="jml_terusan")
                    if st.button("Tambah ke Keranjang", key="btn_terusan"):
                        if not nama_tamu_tiket.strip():
                            st.error("Mohon isi nama pemesan terlebih dahulu!")
                        elif jml_terusan > 0:
                            st.session_state.keranjang.append({
                                "Tipe": "Tiket Masuk",
                                "Detail": f"Tiket Masuk Terusan (x{jml_terusan}) | Tgl: {tgl_kunjungan_tiket}",
                                "Nama": nama_tamu_tiket,
                                "Subtotal": 75000 * jml_terusan
                            })
                            st.success("✅ Berhasil ditambahkan ke keranjang!")
                        else:
                            st.warning("Jumlah minimal 1.")

        # TAB 2: WAHANA PERMAINAN
        with tab2:
            st.subheader("🎢 Wahana Permainan & Petualangan")
            nama_tamu_wahana = st.text_input("Nama Pengunjung Wahana:", key="nama_wahana")
            tgl_kunjungan_wahana = st.date_input("Tanggal Main Wahana:", value=datetime.date.today(), key="tgl_wahana")

            w1, w2, w3 = st.columns(3)
            with w1:
                with st.container(border=True):
                    st.image("https://images.unsplash.com/photo-1513836279014-a89f7a76ae86?w=600&q=80", width="stretch")
                    st.write("#### 🦊 Flying Fox")
                    st.write("Meluncur di atas lembah pinus.")
                    st.write("**Rp 40.000 / orang**")
                    if st.button("Pilih Flying Fox", key="ff"):
                        if not nama_tamu_wahana.strip():
                            st.error("Isi nama pengunjung!")
                        else:
                            st.session_state.keranjang.append({
                                "Tipe": "Wahana",
                                "Detail": f"Flying Fox | Tgl: {tgl_kunjungan_wahana}",
                                "Nama": nama_tamu_wahana,
                                "Subtotal": 40000
                            })
                            st.success("✅ Masuk keranjang!")
            with w2:
                with st.container(border=True):
                    st.image("https://images.unsplash.com/photo-1558981403-c5f9899a28bc?w=600&q=80", width="stretch")
                    st.write("#### 🏍️ Sewa ATV")
                    st.write("Jalur off-road hutan pinus (30 Menit).")
                    st.write("**Rp 100.000 / unit**")
                    if st.button("Pilih ATV", key="atv"):
                        if not nama_tamu_wahana.strip():
                            st.error("Isi nama pengunjung!")
                        else:
                            st.session_state.keranjang.append({
                                "Tipe": "Wahana",
                                "Detail": f"Sewa ATV 30 Menit | Tgl: {tgl_kunjungan_wahana}",
                                "Nama": nama_tamu_wahana,
                                "Subtotal": 100000
                            })
                            st.success("✅ Masuk keranjang!")
            with w3:
                with st.container(border=True):
                    st.image("https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=600&q=80", width="stretch")
                    st.write("#### 🌉 Sky Bridge")
                    st.write("Tiket masuk jembatan gantung estetika.")
                    st.write("**Rp 25.000 / orang**")
                    if st.button("Pilih Sky Bridge", key="sb"):
                        if not nama_tamu_wahana.strip():
                            st.error("Isi nama pengunjung!")
                        else:
                            st.session_state.keranjang.append({
                                "Tipe": "Wahana",
                                "Detail": f"Sky Bridge | Tgl: {tgl_kunjungan_wahana}",
                                "Nama": nama_tamu_wahana,
                                "Subtotal": 25000
                            })
                            st.success("✅ Masuk keranjang!")

        # TAB 3: PENYEWAAN & AKOMODASI
        with tab3:
            st.subheader("🚗 Penyewaan Kendaraan, Hotel, Camp, & Tour Guide")
            nama_penyewa = st.text_input("Nama Penyewa / Pemesan:", key="nama_sewa")
            tgl_mulai_sewa = st.date_input("Tanggal Mulai Reservasi / Sewa:", value=datetime.date.today(), key="tgl_sewa")

            s1, s2 = st.columns(2)
            with s1:
                with st.container(border=True):
                    st.image("https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=600&q=80", width="stretch")
                    st.write("#### 🚙 Sewa Kendaraan (Buggy/Mobil)")
                    st.write("Keliling desa wisata seharian.")
                    st.write("**Rp 200.000 / hari**")
                    if st.button("Sewa Kendaraan", key="sw_kasa"):
                        if not nama_penyewa.strip():
                            st.error("Isi nama penyewa!")
                        else:
                            st.session_state.keranjang.append({
                                "Tipe": "Penyewaan",
                                "Detail": f"Sewa Kendaraan | Tgl: {tgl_mulai_sewa}",
                                "Nama": nama_penyewa,
                                "Subtotal": 200000
                            })
                            st.success("✅ Masuk keranjang!")

                with st.container(border=True):
                    st.image("https://images.unsplash.com/photo-1510312305653-8ed496efae75?w=600&q=80", width="stretch")
                    st.write("#### ⛺ Sewa Camp / Glamping")
                    st.write("Pine Valley Glamping (1 Malam).")
                    st.write("**Rp 500.000 / malam**")
                    if st.button("Sewa Glamping", key="sw_glamp"):
                        if not nama_penyewa.strip():
                            st.error("Isi nama penyewa!")
                        else:
                            st.session_state.keranjang.append({
                                "Tipe": "Penyewaan",
                                "Detail": f"Pine Valley Glamping (1 Malam) | Check-in: {tgl_mulai_sewa}",
                                "Nama": nama_penyewa,
                                "Subtotal": 500000
                            })
                            st.success("✅ Masuk keranjang!")

            with s2:
                with st.container(border=True):
                    st.image("https://images.unsplash.com/photo-1587061949409-02df41d5e562?w=600&q=80", width="stretch")
                    st.write("#### 🏨 Sewa Hotel / Vila Kayu")
                    st.write("Nusantara Wooden Villa (1 Malam).")
                    st.write("**Rp 1.200.000 / malam**")
                    if st.button("Sewa Vila", key="sw_vila"):
                        if not nama_penyewa.strip():
                            st.error("Isi nama penyewa!")
                        else:
                            st.session_state.keranjang.append({
                                "Tipe": "Penyewaan",
                                "Detail": f"Nusantara Wooden Villa (1 Malam) | Check-in: {tgl_mulai_sewa}",
                                "Nama": nama_penyewa,
                                "Subtotal": 1200000
                            })
                            st.success("✅ Masuk keranjang!")

                with st.container(border=True):
                    st.image("https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=600&q=80", width="stretch")
                    st.write("#### 🧭 Sewa Tour Guide Lokal")
                    st.write("Pemandu wisata berpengalaman (Per Hari).")
                    st.write("**Rp 150.000 / hari**")
                    if st.button("Sewa Guide", key="sw_guide"):
                        if not nama_penyewa.strip():
                            st.error("Isi nama penyewa!")
                        else:
                            st.session_state.keranjang.append({
                                "Tipe": "Penyewaan",
                                "Detail": f"Tour Guide Lokal | Tgl: {tgl_mulai_sewa}",
                                "Nama": nama_penyewa,
                                "Subtotal": 150000
                            })
                            st.success("✅ Masuk keranjang!")

    # --- MENU 3: KERANJANG PESANAN & PEMBAYARAN ---
    elif menu == f"🛒 Keranjang Pesanan ({jumlah_item})":
        st.title("🛒 Keranjang Belanja & Pembayaran")

        if st.session_state.pembayaran_sukses and st.session_state.last_order:
            st.success("🎉 Order Sukses! Pembayaran Anda telah dikonfirmasi.")
            st.info(f"Kode Booking Anda: **ECO-{st.session_state.current_booking_code}**")

            col_qr, col_info = st.columns([1, 2])
            with col_qr:
                st.image("https://upload.wikimedia.org/wikipedia/commons/d/d0/QR_code_for_mobile_English_Wikipedia.svg", width=180, caption="QR E-Ticket Anda")
            with col_info:
                st.write("### Rincian Pesanan:")
                for item in st.session_state.last_order:
                    st.markdown(f"- **{item['Tipe']}**: {item['Detail']} atas nama **{item['Nama']}** (Rp {item['Subtotal']:,.0f})".replace(",", "."))

            st.markdown("---")
            st.write("Ingin melihat daftar lengkap riwayat transaksi atau e-ticket Anda?")
            if st.button("🎟️ Pergi ke Menu E-Ticket & Riwayat", type="primary"):
                st.session_state.pembayaran_sukses = False
                st.rerun()

        elif len(st.session_state.keranjang) == 0:
            st.warning("Keranjang belanja kamu masih kosong. Silakan pilih tiket atau layanan dari menu katalog.")
            st.session_state.menunggu_pembayaran = False
        else:
            df_cart = pd.DataFrame(st.session_state.keranjang)
            st.dataframe(df_cart, width="stretch")

            total_tagihan = df_cart["Subtotal"].sum()
            st.markdown(f"### **Total Pembayaran: Rp {total_tagihan:,.0f}**".replace(",", "."))

            if not st.session_state.menunggu_pembayaran:
                if st.button("💳 Konfirmasi Pesanan", type="primary"):
                    st.session_state.menunggu_pembayaran = True
                    st.rerun()
            else:
                st.markdown("---")
                st.subheader("Pilih Metode Pembayaran:")
                metode_bayar = st.selectbox("Metode:", ["QRIS (Scan & Pay)", "Transfer Bank (BCA/BRI)", "E-Wallet (GoPay/OVO)"])

                if metode_bayar == "QRIS (Scan & Pay)":
                    st.info("Silakan scan kode QR di bawah ini untuk membayar:")
                    st.image("https://upload.wikimedia.org/wikipedia/commons/d/d0/QR_code_for_mobile_English_Wikipedia.svg", width=200)
                elif metode_bayar == "Transfer Bank (BCA/BRI)":
                    st.info("Silakan transfer ke Rekening Desa Wisata Nusantara Highland:\n**Bank BCA: 1234-5678-90** (a.n. Badan Usaha Milik Desa)")
                else:
                    st.info("Silakan transfer via E-Wallet ke nomor:\n**0812-3456-7890** (OVO/GoPay/DANA)")

                if st.button("✅ Selesaikan Pembayaran", type="primary"):
                    booking_num = random.randint(100000, 999999)
                    id_trx = f"ECO-{booking_num}"
                    tgl_str = str(datetime.date.today())

                    gagal_kirim = []
                    for item in st.session_state.keranjang:
                        st.session_state.riwayat_transaksi.append({
                            "Tanggal": tgl_str,
                            "Keterangan": f"{item['Tipe']} - {item['Detail']}",
                            "Kategori": "Pendapatan Usaha",
                            "Jumlah (Rp)": item['Subtotal']
                        })

                        payload = {
                            "id_transaksi": id_trx,
                            "id": id_trx,
                            "tanggal": tgl_str,
                            "nama": item["Nama"],
                            "item": f"{item['Tipe']} - {item['Detail']}",
                            "jumlah": _ekstrak_jumlah(item["Detail"]),
                            "total": int(item["Subtotal"]),
                            "status": f"Lunas ({metode_bayar})"
                        }
                        ok, pesan_err = kirim_transaksi_ke_sheets(payload)
                        if not ok:
                            gagal_kirim.append(pesan_err)

                    st.session_state.last_order = st.session_state.keranjang.copy()
                    st.session_state.current_booking_code = booking_num
                    st.session_state.keranjang = []
                    st.session_state.menunggu_pembayaran = False
                    st.session_state.pembayaran_sukses = True

                    if gagal_kirim:
                        st.warning(f"Pembayaran tercatat lokal, tapi gagal kirim ke Google Sheets: {gagal_kirim[0]}")
                    else:
                        st.rerun()

    # --- MENU 4: E-TICKET & RIWAYAT ---
    elif menu == "🎟️ E-Ticket & Riwayat":
        st.title("🎟️ E-Ticket & Bukti Pesanan")

        if st.session_state.last_order is None or len(st.session_state.last_order) == 0:
            st.info("Belum ada transaksi yang diselesaikan pada sesi ini. Silakan lakukan pemesanan dan pembayaran terlebih dahulu.")
        else:
            code_booking = st.session_state.current_booking_code if st.session_state.current_booking_code else random.randint(100000, 999999)
            st.success(f"✅ Kode Booking Anda: **ECO-{code_booking}**")
            st.write("Berikut adalah rincian e-ticket/pesanan yang berhasil dibayar:")

            for item in st.session_state.last_order:
                st.markdown(f"- **{item['Tipe']}**: {item['Detail']} atas nama **{item['Nama']}** (Rp {item['Subtotal']:,.0f})".replace(",", "."))

            st.balloons()