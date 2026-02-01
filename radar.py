import streamlit as st
import requests
import pandas as pd

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="Aero Ops 360", page_icon="✈️", layout="wide")

# --- TASARIM (CSS) ---
st.markdown("""
    <style>
    .stApp { background-color: #0e1117; }
    
    /* Kart Tasarımı */
    div[data-testid="metric-container"] {
        background-color: #1a1c24;
        border: 1px solid #303340;
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.2);
    }
    div[data-testid="metric-container"]:hover {
        border-color: #00d2ff; /* Üzerine gelince mavi parlasın */
    }
    
    /* Harita Kenarlığı */
    .stMap { border: 1px solid #444; border-radius: 12px; }
    
    /* Başlık Rengi */
    h1 { color: white; font-weight: 800; }
    </style>
    """, unsafe_allow_html=True)

# --- BAŞLIK ALANI (Yeni İkon ve İsim) ---
c1, c2 = st.columns([1, 8])
with c1:
    # Radar İkonu
    st.image("https://cdn-icons-png.flaticon.com/512/5726/5726530.png", width=70)
with c2:
    st.title("AERO OPS 360")
    st.markdown("*Advanced Aviation Monitoring System* | Developed by **Talha Güzel**")

st.markdown("---")

# --- SOL MENÜ ---
with st.sidebar:
    st.header("🎮 Kule Kontrol")
    kod = st.text_input("Meydan Kodu (ICAO):", value="LTFJ").upper()
    
    st.markdown("### ⚡ Hızlı Erişim")
    col_a, col_b = st.columns(2)
    if col_a.button("IST (LTFM)"): kod = "LTFM"
    if col_b.button("SAW (LTFJ)"): kod = "LTFJ"
    if col_a.button("ESB (LTAC)"): kod = "LTAC"
    if col_b.button("AYT (LTAI)"): kod = "LTAI"
    
    st.info("💡 **Bilgi:** NOAA veritabanı üzerinden anlık METAR çekilmektedir.")

# --- ANA MOTOR ---
if kod:
    try:
        url = f"https://aviationweather.gov/api/data/metar?ids={kod}&format=json"
        veri = requests.get(url).json()
        
        if len(veri) > 0:
            m = veri[0]
            
            # --- VERİ ANALİZİ ---
            isim = m.get('name', kod)
            
            # Kategori Düzeltme (Bilinmiyor sorununu çözdük)
            cat_raw = m.get("fltcat", None)
            
            # Renk ve İsimlendirme Mantığı
            if cat_raw == "VFR":
                cat_text, cat_color = "GÖREREK UÇUŞ (VFR)", "green"
            elif cat_raw == "MVFR":
                cat_text, cat_color = "MARJİNAL (MVFR)", "blue"
            elif cat_raw == "IFR":
                cat_text, cat_color = "ALETLİ UÇUŞ (IFR)", "red"
            elif cat_raw == "LIFR":
                cat_text, cat_color = "DÜŞÜK IFR (LIFR)", "purple"
            else:
                # Veri gelmezse temiz görünsün
                cat_text, cat_color = "STANDART MOD", "gray"

            # --- EKRAN YERLEŞİMİ ---
            col_loc, col_cat = st.columns([3, 2])
            with col_loc:
                st.subheader(f"📍 {isim}")
                st.caption(f"ICAO: {kod} | Koordinat: {m.get('lat')} / {m.get('lon')}")
            with col_cat:
                st.markdown(f"### :{cat_color}[{cat_text}]")

            # --- GÖSTERGELER ---
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("🌡️ Sıcaklık", f"{m.get('temp', '--')} °C")
            
            # Rüzgar Yönü Oku
            ruzgar_hiz = m.get('wspd', 0)
            k2.metric("💨 Rüzgar", f"{ruzgar_hiz} Kt", f"Yön: {m.get('wdir', 'VRB')}°")
            
            k3.metric("👁️ Görüş", f"{m.get('visib', '--')}+ Mil")
            k4.metric("📊 Basınç", f"{m.get('altim', '--')} hPa")

            st.write("") # Boşluk

            # --- SEKMELER (TABS) ---
            tab1, tab2, tab3 = st.tabs(["🗺️ UYDU & RADAR", "⚠️ RİSK ANALİZİ", "📝 HAM KOD (METAR)"])

            with tab1:
                st.map(pd.DataFrame({'lat': [m.get("lat", 0)], 'lon': [m.get("lon", 0)]}), zoom=12, use_container_width=True)

            with tab2:
                # Akıllı Yorumlayıcı
                c_risk1, c_risk2 = st.columns(2)
                
                # Rüzgar Analizi
                if int(ruzgar_hiz) > 15:
                    c_risk1.error(f"⚠️ **RÜZGAR UYARISI:** {ruzgar_hiz} Knot rüzgar hızı operasyonel limitleri zorlayabilir.")
                else:
                    c_risk1.success("✅ Rüzgar limitler dahilinde, güvenli.")

                # Bulut/Görüş Analizi
                clouds = m.get('clouds', [])
                if clouds:
                    bulut_bilgisi = f"{clouds[0].get('cover')} @ {clouds[0].get('base')} ft"
                    c_risk2.info(f"☁️ **Bulut Durumu:** {bulut_bilgisi}")
                else:
                    c_risk2.success("☀️ Gökyüzü Açık / Veri Yok")

            with tab3:
                st.code(m.get("rawOb", "Veri Yok"), language="text")

        else:
            st.error(f"❌ '{kod}' kodlu havalimanı bulunamadı. Lütfen ICAO kodunu kontrol edin.")
            
    except Exception as e:
        st.error(f"Bağlantı Hatası: {e}")