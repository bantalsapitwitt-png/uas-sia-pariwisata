import streamlit as st
import guest_page
import admin_page

# Konfigurasi Halaman Utama
st.set_page_config(
    page_title="Desa Wisata Nusantara Highland",
    page_icon="🌲",
    layout="wide"
)

# Inisialisasi Session State Role
if 'role' not in st.session_state:
    st.session_state.role = None

# ==========================================
# HALAMAN DEPAN / BERANDA DESA WISATA
# ==========================================
if st.session_state.role is None:
    st.image("https://images.unsplash.com/photo-1506744038136-46273834b3fb?w=1200&q=80", use_container_width=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<h1 style='text-align: center; color: #1B4332;'>🌿 Selamat Datang di Desa Wisata Nusantara Highland</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 18px; color: #2D6A4F;'><b>Rencanakan liburan Anda di desa wisata dan nikmati keindahan alam pegunungan yang asri.</b></p>", unsafe_allow_html=True)
    
    st.markdown("""
    <div style="background-color: #EAF4EC; padding: 20px; border-radius: 10px; margin-bottom: 30px; text-align: center; border: 1px solid #95D5B2;">
        <p style="color: #0D2818; font-size: 15px; margin: 0;">
        Jelajahi berbagai keunikan dan daya tarik desa kami! Mulai dari kawasan hutan pinus yang sejuk, wisata edukasi pertanian lokal, 
        air terjun alami, spot foto jembatan gantung (Sky Bridge), hingga penginapan ramah lingkungan (glamping & vila kayu) 
        yang dikelola langsung oleh masyarakat desa. Rasakan ketenangan dan keramahan lokal di sini!
        </p>
    </div>
    """, unsafe_allow_html=True)

    col_space1, col_box, col_space2 = st.columns([1, 2, 1])
    with col_box:
        with st.container(border=True):
            st.markdown("<h3 style='text-align: center; color: #1B4332;'>✨ Mulai Petualangan Anda</h3>", unsafe_allow_html=True)
            st.markdown("<p style='text-align: center; color: #555; font-size: 14px;'>Silakan masuk sesuai kebutuhan Anda:</p>", unsafe_allow_html=True)
            
            if st.button("🚀 Masuk sebagai Pengunjung / Wisatawan", type="primary", use_container_width=True):
                st.session_state.role = "Pengunjung"
                st.rerun()
                
            st.markdown("<br>", unsafe_allow_html=True)
            
            with st.expander("🛠️ Khusus Pengelola / Admin Desa"):
                pwd = st.text_input("Masukkan Password Pengelola:", type="password", key="pwd_admin")
                if st.button("Masuk Dashboard Admin", use_container_width=True):
                    if pwd == "admin123":
                        st.session_state.role = "Admin"
                        st.rerun()
                    else:
                        st.error("Password salah!")

# ==========================================
# PEMANGGILAN FILE BERDASARKAN AKSES
# ==========================================
elif st.session_state.role == "Pengunjung":
    guest_page.render_guest_page()

elif st.session_state.role == "Admin":
    admin_page.render_admin_page()