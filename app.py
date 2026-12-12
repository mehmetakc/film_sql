import streamlit as st
import sqlite3
import pandas as pd
import math
from datetime import datetime

# --- SAYFA AYARLARI ---
st.set_page_config(
    page_title="SineSQL V2 | 5000+ Film Arşivi & SQL Öneri Platformu",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- ÖZEL KIRMIZI & SİYAH SİNEMATİK CSS ---
st.markdown("""
<style>
    .stApp {
        background-color: #08080a;
        color: #f4f4f5;
    }
    [data-testid="stSidebar"] {
        background-color: #0e0e12;
        border-right: 1px solid #2b0d12;
    }
    .cinema-hero {
        background: linear-gradient(135deg, #240509 0%, #0b0b0e 55%, #1d0407 100%);
        border: 1px solid #4d0b14;
        border-left: 6px solid #e50914;
        border-radius: 14px;
        padding: 24px 28px;
        margin-bottom: 20px;
        box-shadow: 0 10px 32px rgba(229, 9, 20, 0.16);
    }
    .cinema-hero h1 {
        color: #ffffff;
        font-size: 2.05rem;
        font-weight: 800;
        margin: 0 0 6px 0;
        letter-spacing: -0.5px;
    }
    .red-accent {
        color: #e50914;
    }
    .cinema-hero p {
        color: #a1a1aa;
        margin: 0;
        font-size: 0.94rem;
    }
    .movie-card {
        background: linear-gradient(180deg, #131319 0%, #0c0c10 100%);
        border: 1px solid #272730;
        border-top: 3px solid #e50914;
        border-radius: 12px 12px 4px 4px;
        padding: 18px 20px 14px 20px;
        transition: border-color 0.25s ease, box-shadow 0.25s ease;
    }
    .movie-card:hover {
        border-color: #e50914;
        box-shadow: 0 10px 26px rgba(229, 9, 20, 0.2);
    }
    .movie-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 10px;
        margin-bottom: 4px;
    }
    .movie-title {
        font-size: 1.15rem;
        font-weight: 800;
        color: #ffffff;
    }
    .era-tag {
        background-color: #1f1f27;
        color: #d4d4d8;
        border: 1px solid #383846;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.72rem;
        font-weight: 700;
        white-space: nowrap;
    }
    .movie-meta {
        font-size: 0.81rem;
        color: #9ca3af;
        margin-bottom: 8px;
    }
    .movie-desc {
        font-size: 0.86rem;
        color: #d4d4d8;
        line-height: 1.48;
        margin-bottom: 10px;
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }
    .badge-row {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        margin-bottom: 10px;
    }
    .badge-imdb {
        background-color: rgba(245, 197, 24, 0.14);
        color: #f5c518;
        border: 1px solid rgba(245, 197, 24, 0.42);
        padding: 3px 9px;
        border-radius: 6px;
        font-size: 0.78rem;
        font-weight: 700;
    }
    .badge-site {
        background-color: rgba(229, 9, 20, 0.18);
        color: #ff4d57;
        border: 1px solid rgba(229, 9, 20, 0.55);
        padding: 3px 9px;
        border-radius: 6px;
        font-size: 0.78rem;
        font-weight: 700;
    }
    .badge-votes {
        background-color: rgba(255, 255, 255, 0.06);
        color: #a1a1aa;
        border: 1px solid #2e2e38;
        padding: 3px 9px;
        border-radius: 6px;
        font-size: 0.76rem;
    }
    .genre-pill {
        display: inline-block;
        background-color: #1b1b23;
        color: #e4e4e7;
        border: 1px solid #32323f;
        padding: 2px 8px;
        border-radius: 20px;
        font-size: 0.73rem;
        margin-right: 4px;
        margin-bottom: 4px;
    }
    .comment-box {
        background-color: #111116;
        border-left: 3px solid #e50914;
        padding: 8px 12px;
        border-radius: 6px;
        margin-bottom: 8px;
        font-size: 0.84rem;
    }
    .actor-dialog-card {
        background: linear-gradient(135deg, #1b060a 0%, #101015 100%);
        border: 1px solid #4d0b14;
        border-left: 4px solid #e50914;
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 14px;
    }
    .stButton > button {
        background-color: #e50914 !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        background-color: #b80710 !important;
        box-shadow: 0 0 14px rgba(229, 9, 20, 0.45) !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #0f0f14;
        padding: 6px;
        border-radius: 10px;
        border: 1px solid #26262e;
    }
    .stTabs [data-baseweb="tab"] {
        color: #a1a1aa;
        border-radius: 8px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #e50914 !important;
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

DB_PATH = "film_oneri_v2.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS Yonetmenler (
        YonetmenID INTEGER PRIMARY KEY AUTOINCREMENT,
        AdSoyad TEXT NOT NULL UNIQUE,
        Ulke TEXT
    );
    CREATE TABLE IF NOT EXISTS Turler (
        TurID INTEGER PRIMARY KEY AUTOINCREMENT,
        TurAdi TEXT NOT NULL UNIQUE
    );
    CREATE TABLE IF NOT EXISTS Oyuncular (
        OyuncuID INTEGER PRIMARY KEY AUTOINCREMENT,
        AdSoyad TEXT NOT NULL UNIQUE,
        DogumYili INTEGER,
        Ulke TEXT,
        Biyografi TEXT,
        Oduller TEXT
    );
    CREATE TABLE IF NOT EXISTS Filmler (
        FilmID INTEGER PRIMARY KEY AUTOINCREMENT,
        Baslik TEXT NOT NULL UNIQUE,
        YayinYili INTEGER,
        SureDakika INTEGER,
        YonetmenID INTEGER,
        Ozet TEXT,
        IMDbPuani REAL,
        SitePuani REAL DEFAULT 0.0,
        OySayisi INTEGER DEFAULT 0,
        FOREIGN KEY (YonetmenID) REFERENCES Yonetmenler(YonetmenID)
    );
    CREATE TABLE IF NOT EXISTS FilmTurleri (
        FilmID INTEGER,
        TurID INTEGER,
        PRIMARY KEY (FilmID, TurID),
        FOREIGN KEY (FilmID) REFERENCES Filmler(FilmID) ON DELETE CASCADE,
        FOREIGN KEY (TurID) REFERENCES Turler(TurID) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS FilmOyunculari (
        FilmID INTEGER,
        OyuncuID INTEGER,
        PRIMARY KEY (FilmID, OyuncuID),
        FOREIGN KEY (FilmID) REFERENCES Filmler(FilmID) ON DELETE CASCADE,
        FOREIGN KEY (OyuncuID) REFERENCES Oyuncular(OyuncuID) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS Puanlamalar (
        PuanID INTEGER PRIMARY KEY AUTOINCREMENT,
        KullaniciAdi TEXT NOT NULL,
        FilmID INTEGER,
        Puan REAL CHECK (Puan >= 1.0 AND Puan <= 10.0),
        Yorum TEXT,
        Tarih TEXT,
        FOREIGN KEY (FilmID) REFERENCES Filmler(FilmID) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS IzlemeListesi (
        ListeID INTEGER PRIMARY KEY AUTOINCREMENT,
        FilmID INTEGER UNIQUE,
        Durum TEXT DEFAULT 'İzlenecek',
        EklenmeTarihi TEXT,
        FOREIGN KEY (FilmID) REFERENCES Filmler(FilmID) ON DELETE CASCADE
    );
    CREATE TRIGGER IF NOT EXISTS trg_SitePuaniGuncelle_Insert
    AFTER INSERT ON Puanlamalar
    BEGIN
        UPDATE Filmler
        SET 
            SitePuani = ROUND((SELECT AVG(Puan) FROM Puanlamalar WHERE FilmID = NEW.FilmID), 2),
            OySayisi = (SELECT COUNT(*) FROM Puanlamalar WHERE FilmID = NEW.FilmID)
        WHERE FilmID = NEW.FilmID;
    END;
    CREATE TRIGGER IF NOT EXISTS trg_SitePuaniGuncelle_Delete
    AFTER DELETE ON Puanlamalar
    BEGIN
        UPDATE Filmler
        SET 
            SitePuani = COALESCE(ROUND((SELECT AVG(Puan) FROM Puanlamalar WHERE FilmID = OLD.FilmID), 2), 0.0),
            OySayisi = (SELECT COUNT(*) FROM Puanlamalar WHERE FilmID = OLD.FilmID)
        WHERE FilmID = OLD.FilmID;
    END;
    CREATE VIEW IF NOT EXISTS vw_FilmDetaylari AS
    SELECT 
        F.FilmID,
        F.Baslik,
        F.YayinYili,
        F.SureDakika,
        Y.AdSoyad AS Yonetmen,
        Y.Ulke AS Ulke,
        F.IMDbPuani,
        F.SitePuani,
        F.OySayisi,
        (SELECT GROUP_CONCAT(T.TurAdi, ', ') FROM FilmTurleri FT JOIN Turler T ON FT.TurID = T.TurID WHERE FT.FilmID = F.FilmID) AS Turler,
        (SELECT GROUP_CONCAT(O.AdSoyad, ', ') FROM FilmOyunculari FO JOIN Oyuncular O ON FO.OyuncuID = O.OyuncuID WHERE FO.FilmID = F.FilmID) AS Oyuncular,
        F.Ozet
    FROM Filmler F
    LEFT JOIN Yonetmenler Y ON F.YonetmenID = Y.YonetmenID;
    """)
    conn.commit()
    conn.close()

init_db()

def donem_etiketi(yil):
    if yil < 1980:
        return "Klasik Dönem"
    elif yil < 1990:
        return "80'ler"
    elif yil < 2000:
        return "90'lar"
    elif yil < 2010:
        return "2000'ler"
    elif yil < 2020:
        return "2010'lar"
    return "2020'ler"

# --- OYUNCU DETAY POP-UP DIALOG PENCERESİ ---
@st.dialog("🎭 Oyuncu Profili & Filmografi", width="large")
def oyuncu_detay_goster(oyuncu_adi):
    d_conn = get_connection()
    oyuncu_df = pd.read_sql_query("SELECT * FROM Oyuncular WHERE AdSoyad = ?", d_conn, params=[oyuncu_adi])

    if oyuncu_df.empty:
        st.warning("Oyuncu bilgisi bulunamadı.")
        d_conn.close()
        return

    o_row = oyuncu_df.iloc[0]
    dogum = int(o_row["DogumYili"]) if pd.notna(o_row["DogumYili"]) else "Bilinmiyor"
    yas_metni = f" ({2026 - dogum} yaş)" if isinstance(dogum, int) else ""
    ulke = o_row["Ulke"] if pd.notna(o_row["Ulke"]) and o_row["Ulke"] else "Uluslararası"
    biyo = o_row["Biyografi"] if pd.notna(o_row["Biyografi"]) and o_row["Biyografi"] else "SineSQL dev arşivinde kayıtlı sinema oyuncusu."
    oduller = o_row["Oduller"] if pd.notna(o_row["Oduller"]) and o_row["Oduller"] else "Öne çıkan sinema performansları"

    st.markdown(f"""
    <div class="actor-dialog-card">
        <h2 style="margin:0 0 6px 0; color:#ffffff;">🎭 {o_row['AdSoyad']}</h2>
        <div style="color:#a1a1aa; font-size:0.86rem; margin-bottom:10px;">
            🌍 <strong>Ülke:</strong> {ulke} &nbsp;•&nbsp; 📅 <strong>Doğum Yılı:</strong> {dogum}{yas_metni}
        </div>
        <p style="color:#e4e4e7; font-size:0.92rem; line-height:1.55; margin-bottom:10px;">{biyo}</p>
        <div style="background:rgba(245,197,24,0.12); border:1px solid rgba(245,197,24,0.35); color:#f5c518; padding:6px 10px; border-radius:6px; font-size:0.82rem; font-weight:600;">
            {oduller}
        </div>
    </div>
    """, unsafe_allow_html=True)

    filmografi_df = pd.read_sql_query("""
        SELECT F.FilmID, F.Baslik, F.YayinYili, F.SureDakika, Y.AdSoyad AS Yonetmen,
               F.IMDbPuani, F.SitePuani, F.Ozet
        FROM Filmler F
        JOIN FilmOyunculari FO ON F.FilmID = FO.FilmID
        JOIN Oyuncular O ON FO.OyuncuID = O.OyuncuID
        LEFT JOIN Yonetmenler Y ON F.YonetmenID = Y.YonetmenID
        WHERE O.AdSoyad = ?
        ORDER BY F.IMDbPuani DESC, F.YayinYili DESC
    """, d_conn, params=[oyuncu_adi])

    liste_ids = set(pd.read_sql_query("SELECT FilmID FROM IzlemeListesi", d_conn)["FilmID"].tolist())

    st.markdown(f"#### 🎬 SineSQL Arşivindeki Filmleri (`{len(filmografi_df)}` Film)")
    for _, f_row in filmografi_df.iterrows():
        fid = int(f_row["FilmID"])
        c1, c2 = st.columns([3.5, 1.3])
        with c1:
            st.markdown(
                f"**{f_row['Baslik']} ({f_row['YayinYili']})** — 🎥 {f_row['Yonetmen']} | "
                f"⭐ IMDb: `{f_row['IMDbPuani']}` | 🔥 Site: `{f_row['SitePuani']:.2f}`"
            )
            st.caption(f_row["Ozet"])
        with c2:
            if fid in liste_ids:
                st.button("✅ Listemde", key=f"dlg_in_{fid}_{oyuncu_adi}", disabled=True, use_container_width=True)
            else:
                if st.button("➕ Listeme Ekle", key=f"dlg_add_{fid}_{oyuncu_adi}", use_container_width=True):
                    cur = d_conn.cursor()
                    cur.execute(
                        "INSERT OR IGNORE INTO IzlemeListesi (FilmID, Durum, EklenmeTarihi) VALUES (?, ?, ?)",
                        (fid, "İzlenecek", datetime.now().strftime("%Y-%m-%d %H:%M"))
                    )
                    d_conn.commit()
                    st.rerun()
        st.markdown("<hr style='border-color:#26262e; margin:8px 0;'>", unsafe_allow_html=True)

    d_conn.close()

# --- ÜST HERO BANNER ---
st.markdown("""
<div class="cinema-hero">
    <h1>🎬 SİNE<span class="red-accent">SQL</span> V2 • Dünya Sinema Arşivi & Kişiselleştirilmiş Öneri Platformu</h1>
    <p>3NF İlişkisel Veritabanı • Tıklanabilir Oyuncu Filmografileri • Zevk Profili Bazlı Öneri Motoru | <strong>Mehmet Akıcı</strong></p>
</div>
""", unsafe_allow_html=True)

conn = get_connection()

# --- YAN MENÜ: GELİŞMİŞ ARAMA & FİLTRELEME ---
with st.sidebar:
    st.markdown("### 🔍 Akıllı Arama & Filtre")
    arama_metni = st.text_input("Film, Yönetmen, Oyuncu veya Konu", placeholder="Örn: DiCaprio, Nolan, Matrix...")

    turler_df = pd.read_sql_query("SELECT TurAdi FROM Turler ORDER BY TurAdi", conn)
    tum_turler = ["Tümü"] + turler_df["TurAdi"].tolist()
    secilen_tur = st.selectbox("🎭 Alt Dal (Tür) Seçin", tum_turler)

    yil_araligi = st.slider("📅 Yayın Yılı Aralığı", 1920, 2026, (1980, 2026))

    siralama_kriteri = st.radio(
        "📊 Sıralama Ölçütü",
        [
            "IMDb Puanına Göre (Yüksek → Düşük)",
            "Bizim Site Puanına Göre (Yüksek → Düşük)",
            "En Çok Yorum/Oy Alanlar",
            "Yayın Yılına Göre (Yeni → Eski)"
        ]
    )

    min_imdb = st.slider("⭐ Minimum IMDb Puanı", 1.0, 9.5, 6.5, 0.1)

    st.markdown("---")
    st.markdown("### 🗄️ Canlı Veritabanı Durumu")
    toplam_film = pd.read_sql_query("SELECT COUNT(*) as c FROM Filmler", conn)["c"][0]
    toplam_oyuncu = pd.read_sql_query("SELECT COUNT(*) as c FROM Oyuncular", conn)["c"][0]
    toplam_oy = pd.read_sql_query("SELECT COUNT(*) as c FROM Puanlamalar", conn)["c"][0]
    liste_sayisi = pd.read_sql_query("SELECT COUNT(*) as c FROM IzlemeListesi", conn)["c"][0]
    st.caption(f"• **Arşivdeki Toplam Film:** {toplam_film:,}")
    st.caption(f"• **Kayıtlı Oyuncu Profili:** {toplam_oyuncu:,}")
    st.caption(f"• **Toplam Yorum & Oy:** {toplam_oy}")
    st.caption(f"• **İzleme Listesindeki Film:** {liste_sayisi}")

# --- HIZLI TÜR BUTONLARI (İLK 11 TÜR) ---
st.markdown("**🎯 Hızlı Kategori (Alt Dal) Seçimi:**")
hizli_turler = tum_turler[:11]
tur_kolonlari = st.columns(len(hizli_turler))
for idx, tur_adi in enumerate(hizli_turler):
    if tur_kolonlari[idx].button(tur_adi, key=f"btn_tur_{tur_adi}", use_container_width=True):
        secilen_tur = tur_adi

# --- SEKMELER ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🍿 Film Arşivi & Oyuncu Profilleri",
    "🤖 Bunları da Sevebilirsiniz (Öneri Motoru)",
    "📌 İzleme Listem",
    "➕ Yeni Film Ekle",
    "💻 SQL Sorgu Laboratuvarı"
])

# ==========================================
# SEKME 1: FİLM ARŞİVİ (SAYFALAMA DESTEKLİ)
# ==========================================
with tab1:
    where_clauses = ["IMDbPuani >= ?", "YayinYili BETWEEN ? AND ?"]
    parametreler = [min_imdb, yil_araligi[0], yil_araligi[1]]

    if arama_metni.strip():
        where_clauses.append("(Baslik LIKE ? OR Yonetmen LIKE ? OR Oyuncular LIKE ? OR Ozet LIKE ?)")
        aranan = f"%{arama_metni.strip()}%"
        parametreler.extend([aranan, aranan, aranan, aranan])

    if secilen_tur != "Tümü":
        where_clauses.append("Turler LIKE ?")
        parametreler.append(f"%{secilen_tur}%")

    where_sql = " AND ".join(where_clauses)

    if "IMDb" in siralama_kriteri:
        order_sql = "ORDER BY IMDbPuani DESC, SitePuani DESC"
    elif "Site Puanına" in siralama_kriteri:
        order_sql = "ORDER BY SitePuani DESC, IMDbPuani DESC"
    elif "En Çok Yorum" in siralama_kriteri:
        order_sql = "ORDER BY OySayisi DESC, IMDbPuani DESC"
    else:
        order_sql = "ORDER BY YayinYili DESC, IMDbPuani DESC"

    # Toplam eşleşen film sayısını al ve sayfalama hesapla
    toplam_sonuc = pd.read_sql_query(f"SELECT COUNT(*) as c FROM vw_FilmDetaylari WHERE {where_sql}", conn, params=parametreler)["c"][0]
    SAYFA_BOYUTU = 20
    toplam_sayfa = max(1, math.ceil(toplam_sonuc / SAYFA_BOYUTU))

    p_col1, p_col2 = st.columns([3, 1])
    with p_col1:
        st.markdown(f"#### Bulunan Film: `{toplam_sonuc:,}` | Dönem: `{yil_araligi[0]}–{yil_araligi[1]}` | Kategori: `{secilen_tur}`")
    with p_col2:
        secilen_sayfa = st.number_input(f"📄 Sayfa (1 - {toplam_sayfa})", min_value=1, max_value=toplam_sayfa, value=1, step=1)

    offset = (secilen_sayfa - 1) * SAYFA_BOYUTU
    sorgu = f"SELECT * FROM vw_FilmDetaylari WHERE {where_sql} {order_sql} LIMIT ? OFFSET ?"
    filmler_df = pd.read_sql_query(sorgu, conn, params=parametreler + [SAYFA_BOYUTU, offset])
    izleme_listesi_ids = set(pd.read_sql_query("SELECT FilmID FROM IzlemeListesi", conn)["FilmID"].tolist())

    if filmler_df.empty:
        st.warning("Seçili kriterlere uygun film bulunamadı. Sol menüden yıl aralığını veya filtreleri genişletebilirsiniz.")
    else:
        cols = st.columns(2)
        for index, row in filmler_df.iterrows():
            col = cols[index % 2]
            f_id = int(row["FilmID"])
            turler_html = "".join([f'<span class="genre-pill">{t.strip()}</span>' for t in str(row["Turler"]).split(",") if t and t != "None"])
            site_puan_gosterim = f"{row['SitePuani']:.2f} / 10" if row["SitePuani"] > 0 else "Henüz Oylanmadı"
            oyuncu_listesi = [o.strip() for o in str(row["Oyuncular"]).split(",") if o and o != "None"][:3]

            with col:
                st.markdown(f"""
                <div class="movie-card">
                    <div class="movie-header">
                        <span class="movie-title">{row['Baslik']} <span style="color:#71717a; font-size:0.95rem;">({row['YayinYili']})</span></span>
                        <span class="era-tag">{donem_etiketi(row['YayinYili'])}</span>
                    </div>
                    <div class="movie-meta">🎥 Yönetmen: <strong>{row['Yonetmen']}</strong> • ⏱️ {row['SureDakika']} dk</div>
                    <div class="badge-row">
                        <span class="badge-imdb">⭐ IMDb: {row['IMDbPuani']}</span>
                        <span class="badge-site">🔥 Bizim Site: {site_puan_gosterim}</span>
                        <span class="badge-votes">💬 {row['OySayisi']} Oy/Yorum</span>
                    </div>
                    <div style="margin-bottom: 8px;">{turler_html}</div>
                    <div class="movie-desc">{row['Ozet']}</div>
                </div>
                """, unsafe_allow_html=True)

                if oyuncu_listesi:
                    o_cols = st.columns(len(oyuncu_listesi))
                    for o_idx, o_adi in enumerate(oyuncu_listesi):
                        if o_cols[o_idx].button(f"🎭 {o_adi}", key=f"actor_{f_id}_{o_idx}", use_container_width=True):
                            oyuncu_detay_goster(o_adi)

                c_btn, c_exp = st.columns([1, 2])
                with c_btn:
                    if f_id in izleme_listesi_ids:
                        st.button("✅ Listemde", key=f"in_list_{f_id}", disabled=True, use_container_width=True)
                    else:
                        if st.button("➕ Listeme Ekle", key=f"add_list_{f_id}", use_container_width=True):
                            cur = conn.cursor()
                            cur.execute(
                                "INSERT OR IGNORE INTO IzlemeListesi (FilmID, Durum, EklenmeTarihi) VALUES (?, ?, ?)",
                                (f_id, "İzlenecek", datetime.now().strftime("%Y-%m-%d %H:%M"))
                            )
                            conn.commit()
                            st.rerun()

                with c_exp:
                    with st.expander(f"💬 Yorumlar ({row['OySayisi']}) & Puan Ver"):
                        yorumlar_df = pd.read_sql_query(
                            "SELECT KullaniciAdi, Puan, Yorum, Tarih FROM Puanlamalar WHERE FilmID = ? ORDER BY PuanID DESC",
                            conn, params=[f_id]
                        )
                        if yorumlar_df.empty:
                            st.caption("Bu filme henüz yorum yapılmamış. İlk yorumu sen yaz!")
                        else:
                            for _, y_row in yorumlar_df.iterrows():
                                yorum_metni = y_row["Yorum"] if y_row["Yorum"] else "*(Sadece puan verildi)*"
                                st.markdown(f"""
                                <div class="comment-box">
                                    <strong>{y_row['KullaniciAdi']}</strong> • <span style="color:#ff4d57; font-weight:700;">⭐ {y_row['Puan']}/10</span>
                                    <span style="color:#71717a; font-size:0.75rem; float:right;">{y_row['Tarih']}</span><br/>
                                    <span style="color:#e4e4e7;">{yorum_metni}</span>
                                </div>
                                """, unsafe_allow_html=True)

                        with st.form(key=f"form_yorum_{f_id}"):
                            y_ad = st.text_input("Adınız", value="Sinema Sever", key=f"ad_{f_id}")
                            y_puan = st.slider("Puanınız", 1.0, 10.0, 9.0, 0.1, key=f"puan_{f_id}")
                            y_metin = st.text_input("Yorumunuz", placeholder="Film hakkındaki düşünceniz...", key=f"metin_{f_id}")
                            if st.form_submit_button("🔥 Gönder & Site Puanını Güncelle"):
                                if y_ad.strip():
                                    cur = conn.cursor()
                                    cur.execute(
                                        "INSERT INTO Puanlamalar (KullaniciAdi, FilmID, Puan, Yorum, Tarih) VALUES (?, ?, ?, ?, ?)",
                                        (y_ad.strip(), f_id, y_puan, y_metin.strip(), datetime.now().strftime("%Y-%m-%d %H:%M"))
                                    )
                                    conn.commit()
                                    st.rerun()

# ==========================================
# SEKME 2: EN SON İZLEDİKLERİNİZE GÖRE ÖNERİ MOTORU
# ==========================================
with tab2:
    st.markdown("### 🤖 En Son İzlediğiniz Filmler Nelerdi?")
    st.write("Son izlediğiniz 1–4 filmi seçin; SQL ilişkisel analiz motoru tür, yönetmen ve oyuncu ortaklıklarını hesaplayarak **'Bunları da Sevebilirsiniz'** listenizi çıkarsın.")

    tum_filmler_list = pd.read_sql_query("SELECT FilmID, Baslik, YayinYili FROM Filmler ORDER BY IMDbPuani DESC, Baslik ASC", conn)
    secenekler = {f"{r['Baslik']} ({r['YayinYili']})": int(r["FilmID"]) for _, r in tum_filmler_list.iterrows()}

    secilen_film_etiketleri = st.multiselect(
        "🎬 En son izlediğiniz filmleri arayıp seçin:",
        options=list(secenekler.keys()),
        default=list(secenekler.keys())[:2] if len(secenekler) >= 2 else None,
        placeholder="Film adı yazın (Örn: Inception, The Dark Knight, Gladiator)..."
    )

    if not secilen_film_etiketleri:
        st.info("👆 Öneri alabilmek için yukarıdan en az 1 izlediğiniz filmi seçin.")
    else:
        secilen_ids = [secenekler[etiket] for etiket in secilen_film_etiketleri]
        placeholders = ",".join(["?"] * len(secilen_ids))

        profil_sorgusu = f"""
        SELECT T.TurAdi, COUNT(*) AS Sayi
        FROM FilmTurleri FT
        JOIN Turler T ON FT.TurID = T.TurID
        WHERE FT.FilmID IN ({placeholders})
        GROUP BY T.TurAdi
        ORDER BY Sayi DESC, T.TurAdi ASC
        LIMIT 3;
        """
        profil_df = pd.read_sql_query(profil_sorgusu, conn, params=secilen_ids)
        baskin_turler = ", ".join(profil_df["TurAdi"].tolist()) if not profil_df.empty else "Karma"

        st.markdown(f"""
        <div style="background: rgba(229,9,20,0.12); border: 1px solid rgba(229,9,20,0.4); border-left: 4px solid #e50914; padding: 12px 16px; border-radius: 10px; margin-bottom: 16px;">
            <strong>🎯 SQL Zevk Profili Analiziniz:</strong> Seçtiğiniz {len(secilen_ids)} filme göre öne çıkan türleriniz: 
            <span style="color:#ff4d57; font-weight:700;">{baskin_turler}</span>
        </div>
        """, unsafe_allow_html=True)

        oneri_sorgusu = f"""
        SELECT 
            F.FilmID,
            F.Baslik,
            F.YayinYili,
            Y.AdSoyad AS Yonetmen,
            F.IMDbPuani,
            F.SitePuani,
            F.Ozet,
            (SELECT COUNT(*) FROM FilmTurleri FT2 
             WHERE FT2.FilmID = F.FilmID 
               AND FT2.TurID IN (SELECT TurID FROM FilmTurleri WHERE FilmID IN ({placeholders}))) AS OrtakTurSayisi,
            (SELECT COUNT(*) FROM FilmOyunculari FO2 
             WHERE FO2.FilmID = F.FilmID 
               AND FO2.OyuncuID IN (SELECT OyuncuID FROM FilmOyunculari WHERE FilmID IN ({placeholders}))) AS OrtakOyuncuSayisi,
            CASE WHEN F.YonetmenID IN (SELECT YonetmenID FROM Filmler WHERE FilmID IN ({placeholders})) THEN 1 ELSE 0 END AS OrtakYonetmen
        FROM Filmler F
        LEFT JOIN Yonetmenler Y ON F.YonetmenID = Y.YonetmenID
        WHERE F.FilmID NOT IN ({placeholders})
          AND F.IMDbPuani >= 6.5
        ORDER BY (OrtakTurSayisi * 22 + OrtakOyuncuSayisi * 18 + OrtakYonetmen * 20 + F.IMDbPuani * 3) DESC
        LIMIT 6;
        """
        oneriler_df = pd.read_sql_query(oneri_sorgusu, conn, params=secilen_ids * 4)
        izleme_listesi_ids_tab2 = set(pd.read_sql_query("SELECT FilmID FROM IzlemeListesi", conn)["FilmID"].tolist())

        st.markdown("#### ✨ Bunları da Sevebilirsiniz")
        o_cols = st.columns(2)
        for idx, r in oneriler_df.iterrows():
            fid = int(r["FilmID"])
            ham_skor = 54 + (r["OrtakTurSayisi"] * 10) + (r["OrtakOyuncuSayisi"] * 12) + (r["OrtakYonetmen"] * 14)
            eslesme_yuzdesi = min(99, int(ham_skor))

            nedenler = []
            if r["OrtakTurSayisi"] > 0:
                nedenler.append(f"{r['OrtakTurSayisi']} ortak tür")
            if r["OrtakYonetmen"] > 0:
                nedenler.append("aynı yönetmen")
            if r["OrtakOyuncuSayisi"] > 0:
                nedenler.append(f"{r['OrtakOyuncuSayisi']} ortak oyuncu")
            neden_metni = " • ".join(nedenler) if nedenler else "Yüksek IMDb & Site Puanı"

            with o_cols[idx % 2]:
                st.markdown(f"""
                <div class="movie-card" style="margin-bottom:8px;">
                    <div class="movie-header">
                        <span class="movie-title">{r['Baslik']} ({r['YayinYili']})</span>
                        <span style="background:#e50914; color:#fff; padding:3px 9px; border-radius:6px; font-size:0.78rem; font-weight:800;">%{eslesme_yuzdesi} Eşleşme</span>
                    </div>
                    <div class="movie-meta">🎥 {r['Yonetmen']} • 📌 Neden: <strong>{neden_metni}</strong></div>
                    <div class="badge-row">
                        <span class="badge-imdb">⭐ IMDb: {r['IMDbPuani']}</span>
                        <span class="badge-site">🔥 Site Puanı: {r['SitePuani']:.2f}</span>
                    </div>
                    <div class="movie-desc">{r['Ozet']}</div>
                </div>
                """, unsafe_allow_html=True)

                if fid in izleme_listesi_ids_tab2:
                    st.button("✅ İzleme Listemde", key=f"rec_in_{fid}", disabled=True, use_container_width=True)
                else:
                    if st.button("➕ Bunları da İzle (Listeme Ekle)", key=f"rec_add_{fid}", use_container_width=True):
                        cur = conn.cursor()
                        cur.execute(
                            "INSERT OR IGNORE INTO IzlemeListesi (FilmID, Durum, EklenmeTarihi) VALUES (?, ?, ?)",
                            (fid, "İzlenecek", datetime.now().strftime("%Y-%m-%d %H:%M"))
                        )
                        conn.commit()
                        st.rerun()

# ==========================================
# SEKME 3: İZLEME LİSTEM
# ==========================================
with tab3:
    st.markdown("### 📌 Kişisel İzleme Listem (`IzlemeListesi` Tablosu)")
    liste_df = pd.read_sql_query("""
        SELECT I.ListeID, F.FilmID, F.Baslik AS Film, F.YayinYili AS Yıl, F.SureDakika AS Süre_Dk,
               Y.AdSoyad AS Yönetmen, F.IMDbPuani AS IMDb, F.SitePuani AS Site_Puanı, I.Durum, I.EklenmeTarihi
        FROM IzlemeListesi I
        JOIN Filmler F ON I.FilmID = F.FilmID
        LEFT JOIN Yonetmenler Y ON F.YonetmenID = Y.YonetmenID
        ORDER BY I.ListeID DESC
    """, conn)

    if liste_df.empty:
        st.info("İzleme listeniz şu an boş. Kartların altından **➕ Listeme Ekle** butonuna basarak film ekleyebilirsiniz.")
    else:
        toplam_dk = int(liste_df["Süre_Dk"].sum())
        st.markdown(f"**Listedeki Film Sayısı:** `{len(liste_df)}` • **Toplam İzleme Süresi:** `{toplam_dk} dakika (~{toplam_dk/60:.1f} saat)`")
        for _, l_row in liste_df.iterrows():
            c1, c2, c3 = st.columns([4, 2, 1])
            c1.markdown(f"**{l_row['Film']} ({l_row['Yıl']})** — 🎥 {l_row['Yönetmen']} | ⭐ IMDb: `{l_row['IMDb']}` | 🔥 Site: `{l_row['Site_Puanı']}`")
            c2.caption(f"Durum: **{l_row['Durum']}** • {l_row['EklenmeTarihi']}")
            if c3.button("🗑️ Kaldır", key=f"del_list_{l_row['ListeID']}"):
                cur = conn.cursor()
                cur.execute("DELETE FROM IzlemeListesi WHERE ListeID = ?", (int(l_row["ListeID"]),))
                conn.commit()
                st.rerun()

# ==========================================
# SEKME 4: VERİTABANINA YENİ FİLM EKLE
# ==========================================
with tab4:
    st.markdown("### ➕ Arşive Yeni Film Ekle")
    with st.form("film_ekle_formu"):
        yeni_baslik = st.text_input("Film Adı", placeholder="Örn: Tenet")
        c1, c2, c3 = st.columns(3)
        yeni_yil = c1.number_input("Yayın Yılı", 1920, 2026, 2020)
        yeni_sure = c2.number_input("Süre (Dakika)", 60, 300, 150)
        yeni_imdb = c3.number_input("IMDb Puanı", 1.0, 10.0, 8.0, 0.1)
        yeni_yonetmen = st.text_input("Yönetmen Adı", placeholder="Örn: Christopher Nolan")

        oc1, oc2, oc3 = st.columns([2, 1, 1])
        yeni_oyuncu = oc1.text_input("Başrol Oyuncusu", placeholder="Örn: John David Washington")
        yeni_oyuncu_yil = oc2.number_input("Oyuncu Doğum Yılı", 1930, 2015, 1984)
        yeni_oyuncu_ulke = oc3.text_input("Oyuncu Ülkesi", placeholder="Örn: ABD")
        yeni_oyuncu_biyo = st.text_input("Oyuncu Kısa Biyografi (İsteğe Bağlı)")

        yeni_turler = st.multiselect("Film Türleri (Alt Dallar)", turler_df["TurAdi"].tolist(), default=["Aksiyon", "Bilim Kurgu"])
        yeni_ozet = st.text_area("Film Özeti", placeholder="Filmin kısa konusu...")

        if st.form_submit_button("🎬 Filmi Veritabanına Kaydet"):
            if yeni_baslik.strip() and yeni_yonetmen.strip() and yeni_turler:
                try:
                    c = conn.cursor()
                    c.execute("INSERT OR IGNORE INTO Yonetmenler (AdSoyad, Ulke) VALUES (?, ?)", (yeni_yonetmen.strip(), "Uluslararası"))
                    c.execute("SELECT YonetmenID FROM Yonetmenler WHERE AdSoyad = ?", (yeni_yonetmen.strip(),))
                    yon_id = c.fetchone()[0]

                    c.execute(
                        "INSERT INTO Filmler (Baslik, YayinYili, SureDakika, YonetmenID, Ozet, IMDbPuani) VALUES (?, ?, ?, ?, ?, ?)",
                        (yeni_baslik.strip(), int(yeni_yil), int(yeni_sure), yon_id, yeni_ozet.strip(), float(yeni_imdb))
                    )
                    yeni_film_id = c.lastrowid

                    for t in yeni_turler:
                        c.execute("SELECT TurID FROM Turler WHERE TurAdi = ?", (t,))
                        t_id = c.fetchone()[0]
                        c.execute("INSERT INTO FilmTurleri (FilmID, TurID) VALUES (?, ?)", (yeni_film_id, t_id))

                    if yeni_oyuncu.strip():
                        c.execute(
                            "INSERT OR IGNORE INTO Oyuncular (AdSoyad, DogumYili, Ulke, Biyografi) VALUES (?, ?, ?, ?)",
                            (yeni_oyuncu.strip(), int(yeni_oyuncu_yil), yeni_oyuncu_ulke.strip() or "Uluslararası", yeni_oyuncu_biyo.strip() or None)
                        )
                        c.execute("SELECT OyuncuID FROM Oyuncular WHERE AdSoyad = ?", (yeni_oyuncu.strip(),))
                        oy_id = c.fetchone()[0]
                        c.execute("INSERT INTO FilmOyunculari (FilmID, OyuncuID) VALUES (?, ?)", (yeni_film_id, oy_id))

                    conn.commit()
                    st.success(f"🎉 **{yeni_baslik}** ilişkisel veritabanına başarıyla eklendi!")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("Bu isimde bir film zaten veritabanında kayıtlı.")
            else:
                st.warning("Lütfen film adı, yönetmen ve en az bir tür seçin.")

# ==========================================
# SEKME 5: CANLI SQL SORGU LABORATUVARI
# ==========================================
with tab5:
    st.markdown("### 💻 Canlı SQL Sorgu Çalıştırıcı (`SELECT` Analiz Laboratuvarı)")
    hazir_sorgular = {
        "1. Türlere Göre Film Sayısı ve Ortalama IMDb Puanları (GROUP BY)": """SELECT T.TurAdi AS Kategori, COUNT(FT.FilmID) AS FilmSayisi, ROUND(AVG(F.IMDbPuani), 2) AS Ort_IMDb
FROM Turler T
LEFT JOIN FilmTurleri FT ON T.TurID = FT.TurID
LEFT JOIN Filmler F ON FT.FilmID = F.FilmID
GROUP BY T.TurAdi
ORDER BY FilmSayisi DESC;""",
        "2. En Çok Filmi Bulunan Yönetmenler (TOP 15)": """SELECT Y.AdSoyad AS Yönetmen, COUNT(F.FilmID) AS FilmSayisi, ROUND(AVG(F.IMDbPuani), 2) AS Ort_IMDb
FROM Yonetmenler Y
JOIN Filmler F ON Y.YonetmenID = F.YonetmenID
WHERE Y.AdSoyad <> 'Bilinmeyen Yönetmen'
GROUP BY Y.YonetmenID
ORDER BY FilmSayisi DESC, Ort_IMDb DESC
LIMIT 15;""",
        "3. En Çok Filmde Oynayan Oyuncular (TOP 15)": """SELECT O.AdSoyad AS Oyuncu, COUNT(FO.FilmID) AS FilmSayisi
FROM Oyuncular O
JOIN FilmOyunculari FO ON O.OyuncuID = FO.OyuncuID
GROUP BY O.OyuncuID
ORDER BY FilmSayisi DESC
LIMIT 15;"""
    }

    secilen_hazir = st.selectbox("Hazır Analitik Sorgu Seçin:", list(hazir_sorgular.keys()))
    sql_input = st.text_area("Çalıştırılacak SQL Sorgusu:", value=hazir_sorgular[secilen_hazir], height=130)

    if st.button("▶️ SQL Sorgusunu Çalıştır"):
        temiz_sql = sql_input.strip()
        if temiz_sql.upper().startswith("SELECT"):
            try:
                sonuc_df = pd.read_sql_query(temiz_sql, conn)
                st.dataframe(sonuc_df, use_container_width=True, hide_index=True)
            except Exception as e:
                st.error(f"SQL Söz Dizimi Hatası: {e}")
        else:
            st.error("Güvenlik nedeniyle yalnızca `SELECT` sorgularına izin verilmektedir.")

conn.close()