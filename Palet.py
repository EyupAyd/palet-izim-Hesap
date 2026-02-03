# -*- coding: utf-8 -*-
"""
Created on Tue Feb  3 13:16:08 2026

@author: 5
"""

import streamlit as st
import matplotlib.pyplot as plt
import math

# Sayfa Yapılandırması
st.set_page_config(page_title="Lojistik Planlayıcı", layout="wide")

st.title("📦 Bobin, Palet ve Konteyner Optimizasyonu")
st.markdown("---")

# 1. PARAMETRE GİRİŞLERİ (Sol Panel)
with st.sidebar:
    st.header("⚙️ Ölçüler")
    b_cap = st.number_input("Bobin Çapı (cm)", value=25.0)
    b_kg = st.number_input("Bobin Ağırlığı (kg)", value=4.9)
    st.divider()
    p_en = st.number_input("Palet Eni (cm)", value=113.0)
    p_boy = st.number_input("Palet Boyu (cm)", value=113.0)
    tasma = st.slider("İzin Verilen Taşma (cm)", 0, 10, 2)
    st.divider()
    kat = st.number_input("Üst Üste Kat Sayısı", value=8)
    
    st.header("🚢 Konteyner Tipi")
    k_tipi = st.selectbox("Tip Seçiniz", ["40 HQ", "40 Standart", "20 Standart"])
    
    # Konteyner palet kapasiteleri (Tahmini yerleşim)
    k_kapasite = {"40 HQ": 20, "40 Standart": 20, "20 Standart": 10}
    if p_en == 110 and p_boy == 130: k_kapasite["40 HQ"] = 18 # Özel ölçü düzeltmesi

# 2. HESAPLAMA MANTIĞI
eff_en = p_en + tasma
eff_boy = p_boy + tasma

# Grid Hesaplama
g_en = int(eff_en // b_cap)
g_boy = int(eff_boy // b_cap)
toplam_grid = g_en * g_boy

# Arı Kovanı (Staggered) Hesaplama
h = b_cap * 0.866
n_rows = int(((eff_boy - b_cap) // h) + 1)
r1 = int(eff_en // b_cap)
r2 = int((eff_en - (b_cap/2)) // b_cap)

toplam_staggered = 0
for i in range(n_rows):
    toplam_staggered += r1 if i % 2 == 0 else r2

# En verimlisini seç
en_iyi_tek = max(toplam_grid, toplam_staggered)
toplam_bobin_konteyner = en_iyi_tek * kat * k_kapasite[k_tipi]
toplam_tonaj = (toplam_bobin_konteyner * b_kg) / 1000

# 3. GÖRSEL SONUÇLAR
c1, c2, c3, c4 = st.columns(4)
c1.metric("Palet Başı (Kat)", f"{en_iyi_tek} Adet")
c2.metric(f"{kat} Kat Toplam", f"{en_iyi_tek * kat} Adet")
c3.metric(f"Konteyner ({k_tipi})", f"{toplam_bobin_konteyner} Adet")
c4.metric("Toplam Ağırlık", f"{toplam_tonaj:.2f} Ton")

st.divider()

# Tasarım Şeması Bilgisi
col_a, col_b = st.columns(2)
with col_a:
    st.subheader("📋 Yükleme Detayı")
    st.info(f"""
    - **Dizilim Yöntemi:** {"Arı Kovanı (Girintili)" if toplam_staggered > toplam_grid else "Düz (Grid)"}
    - **Palet Başı Ağırlık:** {en_iyi_tek * kat * b_kg:.1f} kg
    - **Konteyner Palet Sayısı:** {k_kapasite[k_tipi]} Adet
    """)



with col_b:
    st.subheader("⚠️ Lojistik Uyarılar")
    if toplam_tonaj > 26:
        st.error("DİKKAT: Toplam ağırlık 26 tonu geçiyor! Konteyner sınırlarını kontrol edin.")
    else:
        st.success("Ağırlık limitleri dahilinde görünüyor.")
        st.subheader("📦 Palet Dizilim Şeması (Kuş Bakışı)")

# Çizim alanı oluştur
fig, ax = plt.subplots(figsize=(8, 8))
ax.set_xlim(-5, p_en + 5)
ax.set_ylim(-5, p_boy + 5)
ax.set_aspect('equal')

# 1. Paleti çiz (Kahverengi çerçeve)
palet_cerceve = plt.Rectangle((0, 0), p_en, p_boy, color='#8B4513', fill=False, linewidth=3, label='Palet Sınırı')
ax.add_patch(palet_cerceve)

# 2. Bobinleri çiz (Arı Kovanı - Staggered Modeli)
# Senin 4-4-4-4-4 (20 adet) düzenini çizer
for r in range(n_rows):
    # Satırdaki bobin sayısı: Çift satırlar r1, tek satırlar r2 kadar
    current_cols = r1 if r % 2 == 0 else r2
    # Tek satırlarda (1, 3, 5...) bobinleri yarım çap kaydır (Arı kovanı etkisi)
    x_offset = (b_cap / 2) if r % 2 != 0 else 0
    
    for c in range(current_cols):
        # Merkez noktalarını hesapla
        merkez_x = x_offset + (c * b_cap) + (b_cap / 2)
        merkez_y = (r * h) + (b_cap / 2)
        
        # Bobini çiz (Mavi daire)
        bobin = plt.Circle((merkez_x, merkez_y), b_cap / 2, color='#1E90FF', alpha=0.7, edgecolor='black')
        ax.add_patch(bobin)
        # Üzerine numara yaz (Opsiyonel)
        # plt.text(merkez_x, merkez_y, f"{r*current_cols+c+1}", ha='center', va='center', fontsize=8)

plt.title(f"Palet Üzeri Dizilim: {toplam_staggered} Adet (Tek Kat)")
plt.axis('off') # Eksenleri gizle daha temiz görünsün

# Streamlit ekranına bas
st.pyplot(fig)