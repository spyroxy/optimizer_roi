import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

from src.data_loader import load_data, calculate_ped, get_sku_baseline
from src.optimization import find_optimal_discount
from src.simulator import simulate_promo, generate_profit_curve

st.set_page_config(page_title="Optimizer Promo Trade FMCG", layout="wide", page_icon="🏷️")

st.title("🏷️ Optimizer Promo Trade FMCG & Simulator Multi-Skenario")

# --- Sidebar Configuration ---
st.sidebar.header("📁 Konfigurasi & Data")
uploaded_file = st.sidebar.file_uploader("Unggah Data Penjualan Historis (CSV)", type=["csv"])

if 'use_template' not in st.session_state:
    st.session_state.use_template = False

if st.sidebar.button("Gunakan Data Template (Contoh)"):
    st.session_state.use_template = True

@st.cache_data
def get_data(file, use_template):
    if file is not None:
        return load_data(file)
    elif use_template:
        sample_path = os.path.join("data", "sample_sales_data.csv")
        if os.path.exists(sample_path):
            return load_data(sample_path)
    return pd.DataFrame()

df = get_data(uploaded_file, st.session_state.use_template)

if df.empty:
    st.info("Harap unggah file CSV penjualan historis, atau klik tombol 'Gunakan Data Template (Contoh)' di menu samping untuk mencoba.")
    st.stop()

st.sidebar.subheader("⚙️ Batasan (Constraints)")
max_discount_limit = st.sidebar.slider(
    "Batas Maksimal Diskon (%)", 
    10, 80, 50, 5,
    help="Batas tertinggi (persentase) diskon yang diizinkan untuk diberikan pada simulasi dan optimasi otomatis."
)

# Calculate PED
ped_results = calculate_ped(df)

# --- Main Dashboard ---
col1, col2 = st.columns([1, 3])

with col1:
    st.subheader("Filter")
    sku_list = df['SKU'].unique()
    selected_sku = st.selectbox("Pilih SKU", sku_list)
    
    baseline = get_sku_baseline(df, selected_sku)
    sku_ped = ped_results.get(selected_sku, -1.5)
    
    st.metric("Estimasi PED", f"{sku_ped:.2f}", help="Price Elasticity of Demand (Elastisitas Harga). Angka negatif menunjukkan seberapa sensitif pelanggan terhadap perubahan harga. Semakin negatif, semakin sensitif.")
    st.metric("Harga Reguler (Baseline)", f"Rp {baseline['Base_Price']:,.0f}", help="Harga normal jual produk kepada konsumen tanpa ada potongan diskon.")
    st.metric("Biaya per Unit (COGS)", f"Rp {baseline['Unit_Cost']:,.0f}", help="Cost of Goods Sold. Modal dasar atau biaya produksi untuk satu buah unit produk.")
    st.metric("Volume Reguler (Baseline)", f"{baseline['Baseline_Volume']}", help="Perkiraan jumlah barang (unit) yang terjual jika tidak ada promo diskon sama sekali.")

with col2:
    st.subheader("⚡ Optimasi Otomatis")
    
    with st.expander("Lihat Rumus (Model Matematika)"):
        st.markdown(r"""
        **1. Estimasi Price Elasticity of Demand (PED)**
        $$\ln(Q) = \alpha + \beta \cdot \ln(P) \implies \text{PED} = \beta$$
        
        **2. Estimasi Volume Lift & Promo Sales**
        $$\text{Volume Lift (\%)} = \text{Diskon (\%)} \times |\text{PED}|$$
        $$Q_{\text{promo}} = Q_{\text{baseline}} \times \left(1 + \frac{\text{Volume Lift}}{100}\right)$$
        
        **3. Fungsi Objektif (Profit)**
        Sistem menggunakan *SciPy* untuk mencari persentase diskon ($d$) yang memaksimalkan keuntungan bersih:
        $$\text{Profit} = \left( Q_{\text{promo}}(d) \times P_{\text{reguler}} \times (1 - d) \right) - \left( Q_{\text{promo}}(d) \times \text{COGS} \right)$$
        """)
        
    with st.expander("💼 Kamus: Terminologi Keuangan & Operasional"):
        st.markdown("""
        - **Baseline Sales Volume ($Q_{\\text{baseline}}$)**: Rata-rata jumlah unit produk yang berhasil terjual pada kondisi normal (tanpa ada promo/diskon apa pun).
        - **Regular Price ($P_{\\text{reg}}$)**: Harga jual normal produk per unit sebelum dipotong diskon.
        - **COGS / HPP (Cost of Goods Sold / Harga Pokok Penjualan)**: Biaya langsung yang dikeluarkan perusahaan untuk memproduksi 1 unit barang (bahan baku, kemasan, manufaktur).
        - **Promo Sales Volume ($Q_{\\text{promo}}$)**: Perkiraan total unit produk yang akan terjual selama periode promo berjalan.
        - **Volume Lift (%)**: Persentase kenaikan penjualan produk akibat adanya promo dibanding kondisi normal. 
          *(Contoh: Jika penjualan normal 1.000 unit lalu saat promo naik jadi 1.500 unit, Volume Lift-nya adalah +50%)*
        - **Net Revenue**: Total pendapatan kotor yang diterima perusahaan dari hasil penjualan produk selama masa promo.
        - **Net Profit**: Keuntungan bersih yang didapatkan perusahaan setelah total pendapatan dikurangi biaya HPP (COGS) dan seluruh biaya promosi (Fixed Promo Cost).
        - **Margin Dilution (Erosi Margin)**: Kondisi berbahaya di mana volume penjualan naik, tetapi keuntungan bersih justru turun. Ini terjadi karena diskon yang diberikan terlalu besar sehingga kenaikan penjualan tidak mampu menutup biaya diskon tersebut.
        - **ROI Promo (Return on Investment)**: Ukuran efisiensi promosi. Mengukur berapa persen keuntungan tambahan (extra profit) yang didapat dari setiap Rupiah biaya promo yang dikeluarkan.
        """)
    
    with st.expander("🧮 Kamus: Terminologi Matematika & Data Science"):
        st.markdown("""
        - **Price Elasticity of Demand / PED (Elastisitas Harga)**: 
          - *Artinya*: Derajat sensitivitas konsumen terhadap perubahan harga produk.
          - *Cara Baca*: Nilai elastisitas $-1.8$ berarti setiap penurunan harga (diskon) sebesar 10%, volume penjualan diperkirakan akan naik sebesar 18%.
          - Semakin tinggi nilainya secara negatif (konsumen sensitif harga), semakin efektif promosi diskon dilakukan.
        - **Log-Log Regression (Regresi Log-Log)**: Metode statistik yang digunakan aplikasi untuk menghitung nilai elastisitas secara otomatis dengan membaca data transaksi historis di file CSV.
        - **$R^2$ Score (R-Squared / Koefisien Determinasi)**: Nilai antara $0$ sampai $1$ yang menunjukkan seberapa akurat/percaya diri model statistik kita. Nilai $R^2 = 0.85$ berarti 85% perubahan volume penjualan memang disebabkan oleh faktor perubahan harga.
        - **SciPy Optimization Engine (minimize_scalar)**: Algoritma matematika pintar berbasis Python. Algoritma ini bertugas mencari angka persentase diskon paling pas (misal: 14.3%) yang menghasilkan Net Profit paling maksimal, tanpa perlu dicoba secara manual satu per satu.
        """)

    opt_res = find_optimal_discount(
        baseline['Base_Price'], 
        baseline['Unit_Cost'], 
        baseline['Baseline_Volume'], 
        sku_ped, 
        max_discount=max_discount_limit
    )
    
    o_col1, o_col2 = st.columns(2)
    o_col1.metric("Rekomendasi Diskon", f"{opt_res['optimal_discount_pct']:.1f}%", help="Persentase diskon terbaik yang disarankan oleh sistem untuk memaksimalkan keuntungan bersih Anda.")
    o_col2.metric("Ekspektasi Profit Bersih", f"Rp {opt_res['expected_profit']:,.0f}", help="Perkiraan total keuntungan bersih maksimal yang akan Anda dapatkan jika menerapkan diskon yang direkomendasikan.")
    
    # Profit Curve
    discounts, profits, volumes = generate_profit_curve(
        baseline['Base_Price'], baseline['Unit_Cost'], baseline['Baseline_Volume'], sku_ped, max_discount_limit
    )
    
    fig_curve = go.Figure()
    fig_curve.add_trace(go.Scatter(x=discounts, y=profits, mode='lines', name='Profit Bersih', line=dict(color='green')))
    fig_curve.add_vline(x=opt_res['optimal_discount_pct'], line_dash="dash", line_color="red", annotation_text="Optimal")
    fig_curve.update_layout(title="Kurva Profitabilitas", xaxis_title="Diskon (%)", yaxis_title="Profit Bersih (Rp)")
    st.plotly_chart(fig_curve, use_container_width=True)

st.markdown("---")
st.subheader("🔄 Perbandingan Multi-Skenario (A/B/C)")
st.info("Silakan geser persentase diskon pada Skenario A, B, dan C di bawah ini untuk melihat perbandingan prediksi dampak promosinya secara langsung (Volume Penjualan, Total Pendapatan, dan Profit Bersih).")

s_col1, s_col2, s_col3 = st.columns(3)
with s_col1:
    st.markdown("### Skenario A")
    disc_a = st.slider("Diskon A (%)", 0, max_discount_limit, int(opt_res['optimal_discount_pct']))
with s_col2:
    st.markdown("### Skenario B")
    disc_b = st.slider("Diskon B (%)", 0, max_discount_limit, min(int(opt_res['optimal_discount_pct']) + 10, max_discount_limit))
with s_col3:
    st.markdown("### Skenario C")
    disc_c = st.slider("Diskon C (%)", 0, max_discount_limit, max(int(opt_res['optimal_discount_pct']) - 10, 0))

sim_a = simulate_promo(disc_a, baseline['Base_Price'], baseline['Unit_Cost'], baseline['Baseline_Volume'], sku_ped)
sim_b = simulate_promo(disc_b, baseline['Base_Price'], baseline['Unit_Cost'], baseline['Baseline_Volume'], sku_ped)
sim_c = simulate_promo(disc_c, baseline['Base_Price'], baseline['Unit_Cost'], baseline['Baseline_Volume'], sku_ped)

sim_df = pd.DataFrame([
    {'Scenario': 'A', **sim_a},
    {'Scenario': 'B', **sim_b},
    {'Scenario': 'C', **sim_c}
])

# Display Side-by-side Comparison
c1, c2, c3 = st.columns(3)
with c1:
    fig_vol = px.bar(sim_df, x='Scenario', y='new_volume', title="Proyeksi Volume", text_auto='.2s')
    st.plotly_chart(fig_vol, use_container_width=True)
with c2:
    fig_rev = px.bar(sim_df, x='Scenario', y='revenue', title="Proyeksi Pendapatan", text_auto='.2s')
    st.plotly_chart(fig_rev, use_container_width=True)
with c3:
    fig_prof = px.bar(sim_df, x='Scenario', y='net_profit', title="Proyeksi Profit Bersih", text_auto='.2s', color='Scenario', color_discrete_sequence=['#FF4B4B', '#4B4BFF', '#4BFF4B'])
    st.plotly_chart(fig_prof, use_container_width=True)
    
sim_df_display = sim_df[['Scenario', 'discount_pct', 'new_volume', 'volume_lift_pct', 'revenue', 'net_profit']].copy()
sim_df_display.columns = ['Skenario', 'Diskon (%)', 'Volume Baru', 'Kenaikan Volume (%)', 'Pendapatan', 'Profit Bersih']

st.dataframe(sim_df_display.style.format({
    'Diskon (%)': '{:.1f}%',
    'Volume Baru': '{:,.0f}',
    'Kenaikan Volume (%)': '{:.1f}%',
    'Pendapatan': 'Rp {:,.0f}',
    'Profit Bersih': 'Rp {:,.0f}'
}), use_container_width=True)

# Export to Excel
@st.cache_data
def convert_df(df):
    import io
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Simulations')
    return output.getvalue()

excel_data = convert_df(sim_df_display)
st.download_button(
    label="📥 Unduh Skenario ke Excel",
    data=excel_data,
    file_name='skenario_promo.xlsx',
    mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
)


