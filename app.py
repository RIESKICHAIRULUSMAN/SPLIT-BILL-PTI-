import streamlit as st

# Konfigurasi halaman
st.set_page_config(
    page_title="Kalkulator Split Bill",
    page_icon="🍽️",
    layout="centered"
)

def format_rp(angka):
    """Mengubah angka menjadi format Rupiah (contoh: Rp 25.000)."""
    return f"Rp {round(angka):,}".replace(",", ".")

# Inisialisasi data sementara (Session State) untuk Mode Per Menu
if "peserta" not in st.session_state:
    st.session_state.peserta = ["Andi", "Budi", "Citra"]
if "pesanan" not in st.session_state:
    st.session_state.pesanan = []

# Header Aplikasi
st.title("🍽️ Kalkulator Split Bill")
st.caption("Aplikasi Pembagian Tagihan Makan Bersama — Tugas PTI 12")

# Sidebar untuk informasi & tombol demo
with st.sidebar:
    st.header("ℹ️ Tentang Aplikasi")
    st.write(
        "Aplikasi ini membantu menghitung patungan makan bersama secara adil, "
        "baik dibagi rata maupun dihitung berdasarkan menu pesanan masing-masing."
    )
    st.divider()
    st.subheader("🚀 Tombol Cepat (Untuk Demo)")
    if st.button("Isi Contoh Data Pesanan"):
        st.session_state.peserta = ["Andi", "Budi", "Citra"]
        st.session_state.pesanan = [
            {"menu": "Nasi Goreng Spesial", "harga": 35000, "qty": 1, "subtotal": 35000, "pemesan": ["Andi"]},
            {"menu": "Ayam Geprek Sambal Matah", "harga": 28000, "qty": 1, "subtotal": 28000, "pemesan": ["Budi"]},
            {"menu": "Mie Goreng Seafood", "harga": 32000, "qty": 1, "subtotal": 32000, "pemesan": ["Citra"]},
            {"menu": "Es Teh Manis", "harga": 8000, "qty": 3, "subtotal": 24000, "pemesan": ["Andi", "Budi", "Citra"]},
            {"menu": "Kentang Goreng (Sharing)", "harga": 24000, "qty": 1, "subtotal": 24000, "pemesan": ["Andi", "Budi", "Citra"]},
        ]
        st.success("Contoh data berhasil dimuat! Buka tab 'Bagi Per Menu'.")
    if st.button("Reset Semua Data"):
        st.session_state.peserta = ["Andi", "Budi", "Citra"]
        st.session_state.pesanan = []
        st.rerun()

# Pilihan Mode dengan Tab
tab1, tab2 = st.tabs(["⚖️ Bagi Rata", "🧾 Bagi Per Menu (Detail)"])

# ==========================================
# TAB 1: MODE BAGI RATA
# ==========================================
with tab1:
    st.subheader("Hitung Patungan Bagi Rata")
    col1, col2 = st.columns(2)

    with col1:
        total_bon = st.number_input("Total Harga Menu (Rp)", min_value=0, value=150000, step=5000)
        jumlah_orang = st.number_input("Jumlah Orang", min_value=1, value=3, step=1)
        diskon_rata = st.number_input("Diskon / Promo (Rp)", min_value=0, value=0, step=5000)

    with col2:
        pajak_rata = st.number_input("Pajak / PB1 (%)", min_value=0.0, max_value=100.0, value=10.0, step=1.0)
        service_rata = st.number_input("Service Charge (%)", min_value=0.0, max_value=100.0, value=5.0, step=1.0)
        info_bayar_rata = st.text_input("Transfer ke (Opsional)", placeholder="Contoh: BCA 12345678 a.n. Budi")

    # Perhitungan Bagi Rata
    dasar_rata = max(0, total_bon - diskon_rata)
    biaya_service_rata = dasar_rata * (service_rata / 100)
    biaya_pajak_rata = (dasar_rata + biaya_service_rata) * (pajak_rata / 100)
    grand_total_rata = dasar_rata + biaya_service_rata + biaya_pajak_rata
    bayar_per_orang = grand_total_rata / jumlah_orang

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Tagihan Akhir", format_rp(grand_total_rata))
    m2.metric("Bayar Per Orang", format_rp(bayar_per_orang))
    m3.metric("Pajak + Service", format_rp(biaya_pajak_rata + biaya_service_rata))

    # Ringkasan siap salin ke WhatsApp
    teks_wa_rata = (
        f"🧾 *RINCIAN SPLIT BILL (BAGI RATA)*\n"
        f"Subtotal Menu : {format_rp(total_bon)}\n"
        f"Diskon        : -{format_rp(min(diskon_rata, total_bon))}\n"
        f"Service ({service_rata:.0f}%)  : {format_rp(biaya_service_rata)}\n"
        f"Pajak ({pajak_rata:.0f}%)    : {format_rp(biaya_pajak_rata)}\n"
        f"-----------------------------\n"
        f"*Total Akhir  : {format_rp(grand_total_rata)}*\n"
        f"Jumlah Orang  : {jumlah_orang} orang\n"
        f"*Patungan/org : {format_rp(bayar_per_orang)}*"
    )
    if info_bayar_rata.strip():
        teks_wa_rata += f"\n\n💳 Pembayaran ke: {info_bayar_rata.strip()}"

    st.write("📋 **Salin Ringkasan untuk Grup WhatsApp:**")
    st.code(teks_wa_rata, language=None)

# ==========================================
# TAB 2: MODE BAGI PER MENU
# ==========================================
with tab2:
    st.subheader("1. Daftar Teman yang Ikut Makan")

    with st.form("form_peserta", clear_on_submit=True):
        c_nama, c_btn = st.columns([3, 1])
        nama_baru = c_nama.text_input("Tambah Nama Teman", placeholder="Misal: Dika", label_visibility="collapsed")
        tambah_orang = c_btn.form_submit_button("➕ Tambah")
        if tambah_orang:
            nama_bersih = nama_baru.strip()
            if not nama_bersih:
                st.warning("Nama tidak boleh kosong.")
            elif nama_bersih in st.session_state.peserta:
                st.warning(f"Nama '{nama_bersih}' sudah ada di daftar.")
            else:
                st.session_state.peserta.append(nama_bersih)
                st.rerun()

    # Tampilkan daftar peserta & opsi hapus
    if st.session_state.peserta:
        st.write("**Peserta saat ini:** " + ", ".join(st.session_state.peserta))
        with st.expander("Hapus Peserta"):
            hapus_nama = st.selectbox("Pilih nama yang ingin dihapus", st.session_state.peserta)
            if st.button("🗑️ Hapus Peserta Terpilih"):
                st.session_state.peserta.remove(hapus_nama)
                # Bersihkan nama dari pesanan yang sudah ada
                pesanan_baru = []
                for item in st.session_state.pesanan:
                    pemesan_sisa = [p for p in item["pemesan"] if p != hapus_nama]
                    if pemesan_sisa:
                        item["pemesan"] = pemesan_sisa
                        pesanan_baru.append(item)
                st.session_state.pesanan = pesanan_baru
                st.rerun()
    else:
        st.info("Tambahkan minimal 1 peserta terlebih dahulu.")

    st.divider()
    st.subheader("2. Masukkan Menu Pesanan")

    if st.session_state.peserta:
        with st.form("form_pesanan", clear_on_submit=True):
            nama_menu = st.text_input("Nama Makanan / Minuman", placeholder="Contoh: Ayam Bakar / Kentang Goreng")
            c_harga, c_qty = st.columns(2)
            harga_satuan = c_harga.number_input("Harga Satuan (Rp)", min_value=0, value=25000, step=1000)
            qty = c_qty.number_input("Jumlah (Qty)", min_value=1, value=1, step=1)
            pemesan = st.multiselect(
                "Dipesan / Dimakan oleh siapa? (Bisa pilih lebih dari 1 untuk menu patungan)",
                options=st.session_state.peserta,
                default=[st.session_state.peserta[0]]
            )
            submit_menu = st.form_submit_button("➕ Tambah Pesanan")

            if submit_menu:
                if not nama_menu.strip():
                    st.warning("Nama menu wajib diisi.")
                elif harga_satuan <= 0:
                    st.warning("Harga harus lebih dari 0.")
                elif not pemesan:
                    st.warning("Pilih minimal 1 orang pemesan.")
                else:
                    st.session_state.pesanan.append({
                        "menu": nama_menu.strip(),
                        "harga": harga_satuan,
                        "qty": qty,
                        "subtotal": harga_satuan * qty,
                        "pemesan": pemesan
                    })
                    st.rerun()

    # Daftar Pesanan yang sudah diinput
    if st.session_state.pesanan:
        st.write("**Daftar Pesanan Masuk:**")
        tabel_pesanan = []
        for i, item in enumerate(st.session_state.pesanan, start=1):
            tabel_pesanan.append({
                "No": i,
                "Menu": item["menu"],
                "Qty": item["qty"],
                "Harga Satuan": format_rp(item["harga"]),
                "Subtotal": format_rp(item["subtotal"]),
                "Ditanggung Oleh": ", ".join(item["pemesan"])
            })
        st.dataframe(tabel_pesanan, hide_index=True)

        # Hapus salah satu pesanan
        opsi_hapus = [f"{i+1}. {item['menu']} ({format_rp(item['subtotal'])})" for i, item in enumerate(st.session_state.pesanan)]
        c_del1, c_del2 = st.columns([3, 1])
        idx_hapus = c_del1.selectbox("Hapus pesanan tertentu", range(len(opsi_hapus)), format_func=lambda x: opsi_hapus[x], label_visibility="collapsed")
        if c_del2.button("🗑️ Hapus Item"):
            st.session_state.pesanan.pop(idx_hapus)
            st.rerun()

        st.divider()
        st.subheader("3. Pajak, Service, & Diskon")
        p1, p2, p3 = st.columns(3)
        pajak_menu = p1.number_input("Pajak (%)", min_value=0.0, max_value=100.0, value=10.0, step=1.0, key="pajak_m")
        service_menu = p2.number_input("Service (%)", min_value=0.0, max_value=100.0, value=5.0, step=1.0, key="service_m")
        diskon_menu = p3.number_input("Total Diskon (Rp)", min_value=0, value=0, step=5000, key="diskon_m")
        info_bayar_menu = st.text_input("Transfer ke (Opsional)", placeholder="Contoh: DANA 0812xxx a.n. Andi", key="rek_m")

        # Hitung porsi per orang
        subtotal_per_orang = {nama: 0.0 for nama in st.session_state.peserta}
        rincian_menu_orang = {nama: [] for nama in st.session_state.peserta}

        for item in st.session_state.pesanan:
            jumlah_patungan = len(item["pemesan"])
            porsi = item["subtotal"] / jumlah_patungan
            for org in item["pemesan"]:
                if org in subtotal_per_orang:
                    subtotal_per_orang[org] += porsi
                    label_share = f" (patungan {jumlah_patungan} org)" if jumlah_patungan > 1 else ""
                    rincian_menu_orang[org].append(f"{item['menu']} x{item['qty']}{label_share}")

        total_subtotal = sum(subtotal_per_orang.values())
        diskon_efektif = min(diskon_menu, total_subtotal)
        dasar_hitung = max(0.0, total_subtotal - diskon_efektif)
        total_service = dasar_hitung * (service_menu / 100)
        total_pajak = (dasar_hitung + total_service) * (pajak_menu / 100)
        grand_total_menu = dasar_hitung + total_service + total_pajak

        st.divider()
        st.subheader("4. Hasil Pembagian Tagihan")
        k1, k2, k3 = st.columns(3)
        k1.metric("Subtotal Menu", format_rp(total_subtotal))
        k2.metric("Pajak + Service", format_rp(total_pajak + total_service))
        k3.metric("Total Akhir", format_rp(grand_total_menu))

        hasil_tabel = []
        baris_wa = [
            "🧾 *RINCIAN SPLIT BILL PER ORANG*",
            f"Total Tagihan: *{format_rp(grand_total_menu)}*",
            f"(Termasuk Pajak {pajak_menu:.0f}%, Service {service_menu:.0f}%, Diskon {format_rp(diskon_efektif)})",
            "-----------------------------"
        ]

        for nama in st.session_state.peserta:
            sub_org = subtotal_per_orang[nama]
            proporsi = (sub_org / total_subtotal) if total_subtotal > 0 else 0
            disc_org = diskon_efektif * proporsi
            srv_org = total_service * proporsi
            pjk_org = total_pajak * proporsi
            total_org = sub_org - disc_org + srv_org + pjk_org

            hasil_tabel.append({
                "Nama": nama,
                "Pesanan": format_rp(sub_org),
                "Diskon": f"-{format_rp(disc_org)}",
                "Pajak & Service": format_rp(srv_org + pjk_org),
                "Total Bayar": format_rp(total_org)
            })

            menu_txt = ", ".join(rincian_menu_orang[nama]) if rincian_menu_orang[nama] else "Tidak ada pesanan"
            baris_wa.append(f"👤 *{nama}*: *{format_rp(total_org)}*\n   └ {menu_txt}")

        if info_bayar_menu.strip():
            baris_wa.append(f"\n💳 Pembayaran ke: {info_bayar_menu.strip()}")

        st.dataframe(hasil_tabel, hide_index=True)

        teks_wa_menu = "\n".join(baris_wa)
        st.write("📋 **Salin atau Unduh Ringkasan Tagihan:**")
        st.code(teks_wa_menu, language=None)
        st.download_button(
            label="⬇️ Unduh Ringkasan (.txt)",
            data=teks_wa_menu,
            file_name="ringkasan_split_bill.txt",
            mime="text/plain"
        )
    else:
        st.info("Belum ada pesanan. Tambahkan menu di atas, atau klik **'Isi Contoh Data Pesanan'** di menu sebelah kiri (sidebar).")
