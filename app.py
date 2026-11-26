import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# --- SAYFA AYARLARI ---
st.set_page_config(
    page_title="SineSQL | Akıllı Film Öneri & Veritabanı Sistemi",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- ÖZEL KIRMIZI & SİYAH SİNEMATİK CSS ---
st.markdown("""
<style>
    /* Ana Arka Plan ve Genel Metin */
    .stApp {
        background-color: #08080a;
        color: #f4f4f5;
    }
    
    /* Yan Menü (Sidebar) */
    [data-testid="stSidebar"] {
        background-color: #0f0f13;
        border-right: 1px solid #271014;
    }
    
    /* Üst Başlık (Hero Banner) */
    .cinema-hero {
        background: linear-gradient(135deg, #1a0508 0%, #0b0b0e 60%, #24060a 100%);
        border: 1px solid #450a12;
        border-left: 6px solid #e50914;
        border-radius: 14px;
        padding: 26px 30px;
        margin-bottom: 24px;
        box-shadow: 0 10px 30px rgba(229, 9, 20, 0.12);
    }
    .cinema-hero h1 {
        color: #ffffff;
        font-size: 2.1rem;
        font-weight: 800;
        margin: 0 0 6px 0;
        letter-spacing: -0.5px;
    }
    .cinema-hero span.red-accent {
        color: #e50914;
    }
    .cinema-hero p {
        color: #a1a1aa;
        margin: 0;
        font-size: 0.95rem;
    }

    /* Film Kartları */
    .movie-card {
        background: linear-gradient(180deg, #121217 0%, #0c0c10 100%);
        border: 1px solid #26262e;
        border-top: 3px solid #e50914;
        border-radius: 12px;
        padding: 20px;
        height: 100%;
        transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        margin-bottom: 16px;
    }
    .movie-card:hover {
        transform: translateY(-4px);
        border-color: #e50914;
        box-shadow: 0 12px 28px rgba(229, 9, 20, 0.22);
    }
    .movie-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 4px;
    }
    .movie-meta {
        font-size: 0.82rem;
        color: #9ca3af;
        margin-bottom: 12px;
    }
    .movie-desc {
        font-size: 0.88rem;
        color: #d4d4d8;
        line-height: 1.5;
        margin-bottom: 14px;
    }

    /* Puan Rozetleri */
    .badge-row {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        margin-bottom: 12px;
    }
    .badge-imdb {
        background-color: rgba(245, 197, 24, 0.14);
        color: #f5c518;
        border: 1px solid rgba(245, 197, 24, 0.4);
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .badge-site {
        background-color: rgba(229, 9, 20, 0.18);
        color: #ff4d57;
        border: 1px solid rgba(229, 9, 20, 0.55);
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .genre-pill {
        display: inline-block;
        background-color: #1c1c24;
        color: #e4e4e7;
        border: 1px solid #32323e;
        padding: 2px 9px;
        border-radius: 20px;
        font-size: 0.75rem;
        margin-right: 5px;
        margin-bottom: 4px;
    }

    /* Butonlar ve Sekmeler */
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
        box-shadow: 0 0 15px rgba(229, 9, 20, 0.5) !important;
    }
    
    /* Sekme Çizgisi */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #0f0f13;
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

# --- VERİTABANI BAŞLATMA (3NF + TRIGGER + VIEW) ---
DB_PATH = "film_oneri.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Tablolar (MS SQL Server T-SQL Şemasıyla Birebir Uyumlu 3NF Yapı)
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

    CREATE TABLE IF NOT EXISTS Filmler (
        FilmID INTEGER PRIMARY KEY AUTOINCREMENT,
        Baslik TEXT NOT NULL UNIQUE,
        YayinYili INTEGER,
        SureDakika INTEGER,
        YonetmenID INTEGER,
        Ozet TEXT,
        IMDbPuani REAL,
        SitePuani REAL DEFAULT 0.0,
        FOREIGN KEY (YonetmenID) REFERENCES Yonetmenler(YonetmenID)
    );

    CREATE TABLE IF NOT EXISTS FilmTurleri (
        FilmID INTEGER,
        TurID INTEGER,
        PRIMARY KEY (FilmID, TurID),
        FOREIGN KEY (FilmID) REFERENCES Filmler(FilmID) ON DELETE CASCADE,
        FOREIGN KEY (TurID) REFERENCES Turler(TurID) ON DELETE CASCADE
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

    -- TRIGGER: Yeni puan eklendiğinde veya silindiğinde SitePuani otomatik güncellenir
    CREATE TRIGGER IF NOT EXISTS trg_SitePuaniGuncelle_Insert
    AFTER INSERT ON Puanlamalar
    BEGIN
        UPDATE Filmler
        SET SitePuani = ROUND((SELECT AVG(Puan) FROM Puanlamalar WHERE FilmID = NEW.FilmID), 2)
        WHERE FilmID = NEW.FilmID;
    END;

    CREATE TRIGGER IF NOT EXISTS trg_SitePuaniGuncelle_Delete
    AFTER DELETE ON Puanlamalar
    BEGIN
        UPDATE Filmler
        SET SitePuani = COALESCE(ROUND((SELECT AVG(Puan) FROM Puanlamalar WHERE FilmID = OLD.FilmID), 2), 0.0)
        WHERE FilmID = OLD.FilmID;
    END;

    -- VIEW: Filmleri yönetmen ve türleriyle tek tabloda birleştiren görünüm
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
        GROUP_CONCAT(T.TurAdi, ', ') AS Turler,
        F.Ozet
    FROM Filmler F
    LEFT JOIN Yonetmenler Y ON F.YonetmenID = Y.YonetmenID
    LEFT JOIN FilmTurleri FT ON F.FilmID = FT.FilmID
    LEFT JOIN Turler T ON FT.TurID = T.TurID
    GROUP BY F.FilmID;
    """)

    # Başlangıç Verilerini Ekle (Eğer tablo boşsa)
    cur.execute("SELECT COUNT(*) FROM Filmler")
    if cur.fetchone()[0] == 0:
        yonetmenler = [
            ("Christopher Nolan", "İngiltere"),
            ("Denis Villeneuve", "Kanada"),
            ("Quentin Tarantino", "ABD"),
            ("Nuri Bilge Ceylan", "Türkiye"),
            ("Bong Joon-ho", "Güney Kore"),
            ("Çağan Irmak", "Türkiye"),
            ("Francis Ford Coppola", "ABD"),
            ("David Fincher", "ABD"),
            ("Ridley Scott", "İngiltere"),
            ("Peter Jackson", "Yeni Zelanda")
        ]
        cur.executemany("INSERT INTO Yonetmenler (AdSoyad, Ulke) VALUES (?, ?)", yonetmenler)

        turler = [
            ("Aksiyon",), ("Macera",), ("Bilim Kurgu",), ("Dram",),
            ("Gerilim",), ("Suç",), ("Gizem",), ("Tarih",), ("Fantastik",)
        ]
        cur.executemany("INSERT INTO Turler (TurAdi) VALUES (?)", turler)

        filmler = [
            ("Inception", 2010, 148, 1, "Rüyaların içine girerek bilinçaltından fikir çalan uzman bir hırsızın zihin bükücü operasyonu.", 8.8),
            ("Interstellar", 2014, 169, 1, "İnsanlığın geleceğini kurtarmak için solucan deliğinden geçerek yeni yaşanabilir gezegenler arayan ekip.", 8.7),
            ("The Dark Knight", 2008, 152, 1, "Batman, Gotham şehrini kaosa sürükleyen anarşist deha Joker ile psikolojik ve fiziksel bir savaşa girer.", 9.0),
            ("Oppenheimer", 2023, 180, 1, "Manhattan Projesi kapsamında ilk nükleer silahların geliştirilmesinde başrol oynayan J. Robert Oppenheimer'ın hikayesi.", 8.3),
            ("Dune: Part Two", 2024, 166, 2, "Paul Atreides, ailesini yok eden komploculara karşı intikam almak için Chani ve Fremenlerle güçlerini birleştirir.", 8.5),
            ("Blade Runner 2049", 2017, 164, 2, "Genç bir ödül avcısının toplum düzenini yıkabilecek uzun süredir gömülü kalmış bir sırrı keşfetmesi.", 8.0),
            ("Pulp Fiction", 1994, 154, 3, "Los Angeles yeraltı dünyasında iki tetikçi, bir boksör ve bir gangster eşinin kesişen suç hikayeleri.", 8.9),
            ("Kış Uykusu", 2014, 196, 4, "Kapadokya'da küçük bir otel işleten eski tiyatro oyuncusu Aydın'ın eşi ve çevresiyle derin yüzleşmesi.", 8.0),
            ("Parazit", 2019, 132, 5, "İşsiz Kim ailesinin, varlıklı Park ailesinin hayatına tek tek sızmasıyla başlayan sınıf çatışması ve gerilim.", 8.5),
            ("Babam ve Oğlum", 2005, 112, 6, "12 Eylül darbesinin ardından küçük oğluyla birlikte Ege'deki baba ocağına dönen bir gazetecinin dokunaklı hikayesi.", 8.2),
            ("The Godfather", 1972, 175, 7, "Savaş sonrası New York'ta Corleone suç ailesinin kontrolünü babasından devralan Michael Corleone'nin dönüşümü.", 9.2),
            ("Se7en", 1995, 127, 8, "Yedi ölümcül günahı motif olarak kullanan seri katilin izini süren iki dedektifin karanlık soruşturması.", 8.6),
            ("Gladiator", 2000, 155, 9, "İhanete uğrayıp ailesi katledilen Romalı general Maximus'un arenada gladyatör olarak intikam yükselişi.", 8.5),
            ("Yüzüklerin Efendisi: Kralın Dönüşü", 2003, 201, 10, "Orta Dünya'nın kaderini belirleyecek son savaşta Frodo ve Sam'in Tek Yüzük'ü Hüküm Dağı'na ulaştırma mücadelesi.", 9.0)
        ]
        cur.executemany("""
            INSERT INTO Filmler (Baslik, YayinYili, SureDakika, YonetmenID, Ozet, IMDbPuani)
            VALUES (?, ?, ?, ?, ?, ?)
        """, filmler)

        # Film - Tür İlişkileri (Many-to-Many)
        # Tür ID'leri: 1:Aksiyon, 2:Macera, 3:Bilim Kurgu, 4:Dram, 5:Gerilim, 6:Suç, 7:Gizem, 8:Tarih, 9:Fantastik
        film_turleri = [
            (1, 1), (1, 2), (1, 3),         # Inception
            (2, 2), (2, 3), (2, 4),         # Interstellar
            (3, 1), (3, 4), (3, 6),         # The Dark Knight
            (4, 4), (4, 8),                 # Oppenheimer
            (5, 1), (5, 2), (5, 3),         # Dune 2
            (6, 3), (6, 4), (6, 7),         # Blade Runner 2049
            (7, 4), (7, 6),                 # Pulp Fiction
            (8, 4),                         # Kış Uykusu
            (9, 4), (9, 5),                 # Parazit
            (10, 4),                        # Babam ve Oğlum
            (11, 4), (11, 6),               # The Godfather
            (12, 5), (12, 6), (12, 7),      # Se7en
            (13, 1), (13, 2), (13, 8),      # Gladiator
            (14, 1), (14, 2), (14, 9)       # LOTR
        ]
        cur.executemany("INSERT INTO FilmTurleri (FilmID, TurID) VALUES (?, ?)", film_turleri)

        # Örnek Puanlamalar (Trigger otomatik çalışıp SitePuani'ni hesaplayacak)
        puanlamalar = [
            ("Mehmet Akıcı", 1, 9.6, "Kurgu ve görsel efektler sinema tarihinin zirvesi.", "2026-11-20 14:30"),
            ("Ahmet Yılmaz", 1, 9.2, "Her izleyişte yeni bir detay yakalanıyor.", "2026-11-21 19:15"),
            ("Mehmet Akıcı", 2, 9.8, "Bilim kurgu ve duygusallığın kusursuz birleşimi.", "2026-11-22 21:00"),
            ("Zeynep Kaya", 3, 9.4, "Heath Ledger'ın performansı unutulmaz.", "2026-11-23 18:40"),
            ("Mehmet Akıcı", 5, 9.1, "Sinematografi ve ses tasarımı muazzam.", "2026-11-24 22:10"),
            ("Caner Demir", 10, 9.5, "Türk sinemasının en dokunaklı başyapıtı.", "2026-11-25 16:20"),
            ("Mehmet Akıcı", 11, 9.7, "Klasik sinemanın tartışmasız en iyisi.", "2026-11-25 23:05"),
            ("Elif Şahin", 14, 9.5, "Fantastik sinemanın başyapıtı.", "2026-11-26 10:15"),
            ("Burak Öz", 9, 8.9, "Senaryo geçişleri çok zekice kurgulanmış.", "2026-11-26 11:00"),
            ("Mehmet Akıcı", 13, 9.3, "Epik sahneler ve müzikler efsane.", "2026-11-26 11:20")
        ]
        cur.executemany("""
            INSERT INTO Puanlamalar (KullaniciAdi, FilmID, Puan, Yorum, Tarih)
            VALUES (?, ?, ?, ?, ?)
        """, puanlamalar)

    conn.commit()
    conn.close()

init_db()

# --- ÜST HERO BANNER ---
st.markdown("""
<div class="cinema-hero">
    <h1>🎬 SİNE<span class="red-accent">SQL</span> • Akıllı Film Keşif & Veritabanı Platformu</h1>
    <p>3NF İlişkisel Veritabanı Mimarisi • Otomatik SQL Trigger Puanlama • Çoklu Tür & IMDb/Site Puanı Analiz Motoru | Geliştirici: <strong>Mehmet Akıcı</strong></p>
</div>
""", unsafe_allow_html=True)

# --- YAN MENÜ: GELİŞMİŞ ARAMA & FİLTRELEME ---
with st.sidebar:
    st.markdown("### 🔍 Akıllı Arama & Filtre")
    arama_metni = st.text_input("Film, Yönetmen veya Konu Ara", placeholder="Örn: Nolan, Inception, uzay...")

    conn = get_connection()
    turler_df = pd.read_sql_query("SELECT TurAdi FROM Turler ORDER BY TurAdi", conn)
    tum_turler = ["Tümü"] + turler_df["TurAdi"].tolist()

    secilen_tur = st.selectbox("🎭 Alt Dal (Tür) Seçin", tum_turler)

    siralama_kriteri = st.radio(
        "📊 Sıralama Ölçütü",
        [
            "IMDb Puanına Göre (Yüksek → Düşük)",
            "Bizim Site Puanına Göre (Yüksek → Düşük)",
            "Yayın Yılına Göre (Yeni → Eski)",
            "Film Adına Göre (A → Z)"
        ]
    )

    min_imdb = st.slider("⭐ Minimum IMDb Puanı", 7.0, 9.5, 7.5, 0.1)

    st.markdown("---")
    st.markdown("### 🗄️ Veritabanı Özeti")
    toplam_film = pd.read_sql_query("SELECT COUNT(*) as c FROM Filmler", conn)["c"][0]
    toplam_oy = pd.read_sql_query("SELECT COUNT(*) as c FROM Puanlamalar", conn)["c"][0]
    st.caption(f"• **Kayıtlı Film:** {toplam_film} adet")
    st.caption(f"• **Kullanıcı Oyu:** {toplam_oy} değerlendirme")
    st.caption("• **Mimari:** 3NF + Trigger + View")

# --- HIZLI TÜR BUTONLARI (ALT DALLAR) ---
st.markdown("**🎯 Hızlı Kategori (Alt Dal) Seçimi:**")
tur_kolonlari = st.columns(len(tum_turler))
for idx, tur_adi in enumerate(tum_turler):
    if tur_kolonlari[idx].button(tur_adi, key=f"btn_tur_{tur_adi}", use_container_width=True):
        secilen_tur = tur_adi

# --- SEKMELER ---
tab1, tab2, tab3, tab4 = st.tabs([
    "🍿 Film Kataloğu & Filtreleme",
    "🤖 Akıllı Öneri Motoru",
    "⭐ Puan Ver & Yeni Film Ekle",
    "💻 Canlı SQL Sorgu & Mimari Laboratuvarı"
])

# ==========================================
# SEKME 1: FİLM KATALOĞU & FİLTRELEME
# ==========================================
with tab1:
    sorgu = "SELECT * FROM vw_FilmDetaylari WHERE IMDbPuani >= ?"
    parametreler = [min_imdb]

    if arama_metni.strip():
        sorgu += " AND (Baslik LIKE ? OR Yonetmen LIKE ? OR Ozet LIKE ?)"
        aranan = f"%{arama_metni.strip()}%"
        parametreler.extend([aranan, aranan, aranan])

    if secilen_tur != "Tümü":
        sorgu += " AND Turler LIKE ?"
        parametreler.append(f"%{secilen_tur}%")

    if "IMDb" in siralama_kriteri:
        sorgu += " ORDER BY IMDbPuani DESC"
    elif "Site Puanına" in siralama_kriteri:
        sorgu += " ORDER BY SitePuani DESC, IMDbPuani DESC"
    elif "Yayın Yılına" in siralama_kriteri:
        sorgu += " ORDER BY YayinYili DESC"
    else:
        sorgu += " ORDER BY Baslik ASC"

    filmler_df = pd.read_sql_query(sorgu, conn, params=parametreler)

    st.markdown(f"#### Gösterilen Film Sayısı: `{len(filmler_df)}` | Aktif Kategori: `{secilen_tur}`")

    if filmler_df.empty:
        st.warning("Arama kriterlerinize uygun film bulunamadı. Sol menüden filtreleri gevşetebilirsiniz.")
    else:
        cols = st.columns(2)
        for index, row in filmler_df.iterrows():
            col = cols[index % 2]
            turler_html = "".join([f'<span class="genre-pill">{t.strip()}</span>' for t in str(row["Turler"]).split(",")])
            site_puan_gosterim = f"{row['SitePuani']:.2f} / 10" if row["SitePuani"] > 0 else "Henüz Oylanmadı"

            with col:
                st.markdown(f"""
                <div class="movie-card">
                    <div class="movie-title">{row['Baslik']} <span style="color:#71717a; font-size:0.95rem;">({row['YayinYili']})</span></div>
                    <div class="movie-meta">🎥 Yönetmen: <strong>{row['Yonetmen']}</strong> • ⏱️ {row['SureDakika']} dk • 🌍 {row['Ulke']}</div>
                    <div class="badge-row">
                        <span class="badge-imdb">⭐ IMDb: {row['IMDbPuani']}</span>
                        <span class="badge-site">🔥 Bizim Site Puanı: {site_puan_gosterim}</span>
                    </div>
                    <div style="margin-bottom: 10px;">{turler_html}</div>
                    <div class="movie-desc">{row['Ozet']}</div>
                </div>
                """, unsafe_allow_html=True)

# ==========================================
# SEKME 2: AKILLI ÖNERİ MOTORU
# ==========================================
with tab2:
    st.markdown("### 🤖 İlişkisel Tür & Puan Tabanlı Öneri Algoritması")
    st.write("Beğendiğiniz bir filmi seçin; veritabanı ortak tür kesişimlerini (`INNER JOIN` & `GROUP BY`), yönetmen uyumunu ve puan ağırlıklarını hesaplayarak size en yakın filmleri önersin.")

    tum_filmler_list = pd.read_sql_query("SELECT FilmID, Baslik, YayinYili FROM Filmler ORDER BY Baslik", conn)
    secenekler = {f"{r['Baslik']} ({r['YayinYili']})": r["FilmID"] for _, r in tum_filmler_list.iterrows()}

    secilen_film_etiket = st.selectbox("🎬 Referans Filmi Seçin:", list(secenekler.keys()))
    secilen_id = secenekler[secilen_film_etiket]

    # SQL Tabanlı Benzerlik Sorgusu (Stored Procedure Mantığı)
    oneri_sorgusu = """
    SELECT 
        F.FilmID,
        F.Baslik,
        F.YayinYili,
        Y.AdSoyad AS Yonetmen,
        F.IMDbPuani,
        F.SitePuani,
        COUNT(FT2.TurID) AS OrtakTurSayisi,
        (SELECT GROUP_CONCAT(T.TurAdi, ', ') 
         FROM FilmTurleri FT_All 
         JOIN Turler T ON FT_All.TurID = T.TurID 
         WHERE FT_All.FilmID = F.FilmID) AS TumTurler,
        F.Ozet,
        CASE WHEN F.YonetmenID = (SELECT YonetmenID FROM Filmler WHERE FilmID = ?) THEN 12 ELSE 0 END AS YonetmenBonusu
    FROM Filmler F
    INNER JOIN FilmTurleri FT2 ON F.FilmID = FT2.FilmID
    INNER JOIN FilmTurleri FT1 ON FT2.TurID = FT1.TurID
    LEFT JOIN Yonetmenler Y ON F.YonetmenID = Y.YonetmenID
    WHERE FT1.FilmID = ? AND F.FilmID <> ?
    GROUP BY F.FilmID
    ORDER BY (COUNT(FT2.TurID) * 25 + YonetmenBonusu + F.IMDbPuani * 2) DESC
    LIMIT 4;
    """
    oneriler_df = pd.read_sql_query(oneri_sorgusu, conn, params=[secilen_id, secilen_id, secilen_id])

    if not oneriler_df.empty:
        st.success(f"**{secilen_film_etiket}** için veritabanı üzerinden en yüksek eşleşmeye sahip öneriler:")
        o_cols = st.columns(2)
        for idx, r in oneriler_df.iterrows():
            eslesme_yuzdesi = min(99, int(55 + r["OrtakTurSayisi"] * 13 + r["YonetmenBonusu"]))
            with o_cols[idx % 2]:
                st.markdown(f"""
                <div class="movie-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span class="movie-title">{r['Baslik']} ({r['YayinYili']})</span>
                        <span style="background:#e50914; color:#fff; padding:3px 9px; border-radius:6px; font-size:0.78rem; font-weight:800;">%{eslesme_yuzdesi} Eşleşme</span>
                    </div>
                    <div class="movie-meta">🎥 {r['Yonetmen']} • Ortak Tür Sayısı: <strong>{r['OrtakTurSayisi']}</strong></div>
                    <div class="badge-row">
                        <span class="badge-imdb">⭐ IMDb: {r['IMDbPuani']}</span>
                        <span class="badge-site">🔥 Site Puanı: {r['SitePuani']:.2f}</span>
                    </div>
                    <div class="movie-desc">{r['Ozet']}</div>
                </div>
                """, unsafe_allow_html=True)

# ==========================================
# SEKME 3: PUAN VER & YENİ FİLM EKLE (CRUD + TRIGGER)
# ==========================================
with tab3:
    col_puan, col_ekle = st.columns(2)

    with col_puan:
        st.markdown("### ⭐ Filme Puan & Yorum Ver")
        st.caption("Puan gönderdiğinizde arka plandaki `trg_SitePuaniGuncelle` SQL Trigger'ı otomatik çalışarak filmin Site Puanını günceller.")
        with st.form("puan_formu"):
            kullanici = st.text_input("Adınız / Kullanıcı Adınız", value="Ziyaretçi")
            puan_film = st.selectbox("Puanlanacak Film", list(secenekler.keys()), key="puan_film_sec")
            verilen_puan = st.slider("Puanınız (1 - 10)", 1.0, 10.0, 9.0, 0.1)
            yorum = st.text_area("Kısa Yorumunuz", placeholder="Film hakkındaki düşünceleriniz...")
            gonder_btn = st.form_submit_button("🔥 Puanı Kaydet & Trigger'ı Çalıştır")

            if gonder_btn:
                if kullanici.strip():
                    c = conn.cursor()
                    c.execute(
                        "INSERT INTO Puanlamalar (KullaniciAdi, FilmID, Puan, Yorum, Tarih) VALUES (?, ?, ?, ?, ?)",
                        (kullanici.strip(), secenekler[puan_film], verilen_puan, yorum.strip(), datetime.now().strftime("%Y-%m-%d %H:%M"))
                    )
                    conn.commit()
                    st.success(f"✅ Puan kaydedildi! SQL Trigger tetiklendi ve **{puan_film}** filminin Site Puanı güncellendi.")
                    st.rerun()

    with col_ekle:
        st.markdown("### ➕ Veritabanına Yeni Film Ekle")
        st.caption("İlişkisel tablolara (`Yonetmenler`, `Filmler`, `FilmTurleri`) yeni kayıt ekler.")
        with st.form("film_ekle_formu"):
            yeni_baslik = st.text_input("Film Adı", placeholder="Örn: The Prestige")
            c1, c2 = st.columns(2)
            yeni_yil = c1.number_input("Yayın Yılı", 1950, 2030, 2006)
            yeni_sure = c2.number_input("Süre (Dakika)", 60, 300, 130)
            yeni_yonetmen = st.text_input("Yönetmen Adı", placeholder="Örn: Christopher Nolan")
            yeni_imdb = st.slider("IMDb Puanı", 1.0, 10.0, 8.5, 0.1)
            yeni_turler = st.multiselect("Film Türleri (Alt Dallar)", turler_df["TurAdi"].tolist(), default=["Dram", "Gizem"])
            yeni_ozet = st.text_area("Film Özeti", placeholder="Kısa konu açıklaması...")
            ekle_btn = st.form_submit_button("🎬 Filmi Veritabanına Ekle")

            if ekle_btn:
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

                        conn.commit()
                        st.success(f"🎉 **{yeni_baslik}** veritabanına ve seçilen tür tablolarına başarıyla eklendi!")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("Bu isimde bir film zaten veritabanında mevcut.")
                else:
                    st.warning("Lütfen film adı, yönetmen ve en az bir tür seçin.")

    st.markdown("---")
    st.markdown("### 💬 Son Kullanıcı Değerlendirmeleri (Canlı Log)")
    son_yorumlar = pd.read_sql_query("""
        SELECT P.KullaniciAdi AS Kullanıcı, F.Baslik AS Film, P.Puan, P.Yorum, P.Tarih
        FROM Puanlamalar P
        JOIN Filmler F ON P.FilmID = F.FilmID
        ORDER BY P.PuanID DESC LIMIT 10
    """, conn)
    st.dataframe(son_yorumlar, use_container_width=True, hide_index=True)

# ==========================================
# SEKME 4: CANLI SQL SORGU & MİMARİ LABORATUVARI
# ==========================================
with tab4:
    st.markdown("### 💻 Canlı SQL Sorgu Çalıştırıcı (`SELECT` Analiz Laboratuvarı)")
    st.write("Veritabanı üzerinde kendi SQL sorgularınızı çalıştırabilir veya hazır analitik sorguları test edebilirsiniz.")

    hazir_sorgular = {
        "1. Türlere Göre Film Sayısı ve Ortalama IMDb / Site Puanları (GROUP BY)": """SELECT T.TurAdi AS Kategori, COUNT(FT.FilmID) AS FilmSayisi, ROUND(AVG(F.IMDbPuani), 2) AS Ort_IMDb, ROUND(AVG(F.SitePuani), 2) AS Ort_SitePuani
FROM Turler T
LEFT JOIN FilmTurleri FT ON T.TurID = FT.TurID
LEFT JOIN Filmler F ON FT.FilmID = F.FilmID
GROUP BY T.TurAdi
ORDER BY Ort_IMDb DESC;""",
        "2. Yönetmenlerin Film Sayısı ve Ortalama Başarı Puanı": """SELECT Y.AdSoyad AS Yonetmen, Y.Ulke, COUNT(F.FilmID) AS FilmSayisi, ROUND(AVG(F.IMDbPuani), 2) AS Ort_IMDb
FROM Yonetmenler Y
JOIN Filmler F ON Y.YonetmenID = F.YonetmenID
GROUP BY Y.YonetmenID
ORDER BY Ort_IMDb DESC;""",
        "3. Bizim Site Puanı IMDb Puanından Yüksek Olan Filmler (Subquery)": """SELECT Baslik, YayinYili, IMDbPuani, SitePuani, ROUND(SitePuani - IMDbPuani, 2) AS Fark
FROM Filmler
WHERE SitePuani > IMDbPuani
ORDER BY Fark DESC;"""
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
            st.error("Güvenlik nedeniyle bu laboratuvar ekranında yalnızca `SELECT` sorgularına izin verilmektedir.")

conn.close()