import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# --- SAYFA AYARLARI ---
st.set_page_config(
    page_title="SineSQL V2 | Son 30 Yılın Film Arşivi & SQL Öneri Platformu",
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
        font-size: 1.18rem;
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
        font-size: 0.87rem;
        color: #d4d4d8;
        line-height: 1.48;
        margin-bottom: 10px;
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

# --- VERİTABANI MİMARİSİ (V2.1 - 3NF + TRIGGER + VIEW + OYUNCU PROFİL MİGRASYONU) ---
DB_PATH = "film_oneri_v2.db"

OYUNCU_PROFILLERI = {
    "Leonardo DiCaprio": (1974, "ABD", "Titanic, Başlangıç (Inception) ve Diriliş (The Revenant) gibi başyapıtlarla tanınan Akademi Ödüllü Amerikalı aktör ve yapımcı.", "🏆 1 Oscar Ödülü (The Revenant), 3 Altın Küre"),
    "Cillian Murphy": (1976, "İrlanda", "Oppenheimer filmindeki J. Robert Oppenheimer performansı ve Peaky Blinders dizisindeki Thomas Shelby rolüyle tanınan İrlandalı aktör.", "🏆 1 Oscar Ödülü (Oppenheimer), 1 BAFTA"),
    "Christian Bale": (1974, "İngiltere", "Roller için geçirdiği radikal fiziksel dönüşümlerle tanınan, Kara Şövalye üçlemesi ve Prestij filmlerinin yıldızı İngiliz aktör.", "🏆 1 Oscar Ödülü (The Fighter), 2 Altın Küre"),
    "Heath Ledger": (1979, "Avustralya", "The Dark Knight filmindeki ikonik Joker performansıyla sinema tarihine adını altın harflerle yazdıran Avustralyalı aktör.", "🏆 Ölümünden Sonra Oscar Ödülü (The Dark Knight)"),
    "Matthew McConaughey": (1969, "ABD", "Yıldızlararası (Interstellar) ve Sınırsızlar Kulübü (Dallas Buyers Club) filmlerindeki derin karakter oyunculuğuyla öne çıkan aktör.", "🏆 1 Oscar Ödülü, 1 Altın Küre"),
    "Timothée Chalamet": (1995, "ABD / Fransa", "Dune serisindeki Paul Atreides rolüyle modern bilim kurgu sinemasının en dikkat çeken genç kuşak başrol oyuncularından.", "🏆 2 Oscar Adaylığı, SAG Ödülü"),
    "Keanu Reeves": (1964, "Kanada", "The Matrix serisindeki Neo ve John Wick karakterleriyle aksiyon ve bilim kurgu sinemasının kült isimlerinden biri.", "🏆 MTV En İyi Dövüş & Erkek Oyuncu Ödülleri"),
    "Brad Pitt": (1963, "ABD", "Dövüş Kulübü (Fight Club), Se7en ve Bir Zamanlar Hollywood'da gibi filmlerle sinema tarihinin en ikonik yıldızlarından.", "🏆 2 Oscar Ödülü (Oyunculuk ve Yapımcılık)"),
    "Edward Norton": (1969, "ABD", "Dövüş Kulübü, Geçmişin Gölgesinde ve Birdman filmlerindeki yoğun psikolojik performanslarıyla tanınan aktör ve yönetmen.", "🏆 3 Oscar Adaylığı, 1 Altın Küre"),
    "Russell Crowe": (1964, "Yeni Zelanda", "Gladyatör filmindeki General Maximus rolüyle efsaneleşen, Akıl Oyunları filmiyle de hafızalara kazınan aktör.", "🏆 1 Oscar Ödülü (Gladiator), 2 Altın Küre"),
    "Elijah Wood": (1981, "ABD", "Yüzüklerin Efendisi üçlemesinde Frodo Baggins karakterine hayat vererek fantastik sinemanın simge isimlerinden biri oldu.", "🏆 SAG En İyi Oyuncu Kadrosu Ödülü"),
    "Miles Teller": (1987, "ABD", "Whiplash filmindeki hırslı caz davulcusu Andrew Neiman rolüyle eleştirmenlerden tam not alan Amerikalı aktör.", "🏆 BAFTA Yükselen Yıldız Adaylığı"),
    "J.K. Simmons": (1955, "ABD", "Whiplash filmindeki acımasız müzik eğitmeni Terence Fletcher rolüyle sinema tarihinin en unutulmaz performanslarından birini sergiledi.", "🏆 1 Oscar Ödülü (Whiplash), 1 Altın Küre"),
    "Haluk Bilginer": (1954, "Türkiye", "Kış Uykusu'ndaki Aydın rolüyle Altın Palmiye kazanan filmde başrol oynayan, Uluslararası Emmy Ödüllü usta Türk tiyatro ve sinema sanatçısı.", "🏆 Uluslararası Emmy En İyi Erkek Oyuncu Ödülü"),
    "Tom Hardy": (1977, "İngiltere", "Inception, Mad Max: Fury Road ve The Dark Knight Rises filmlerindeki karizmatik ve sert karakterleriyle tanınan İngiliz aktör.", "🏆 1 Oscar Adaylığı, BAFTA Yükselen Yıldız"),
    "Amy Adams": (1974, "ABD", "Geliş (Arrival) filmindeki dilbilimci Louise Banks performansı başta olmak üzere dram ve bilim kurgu türlerinde öne çıkan aktris.", "🏆 6 Oscar Adaylığı, 2 Altın Küre"),
    "Ryan Gosling": (1980, "Kanada", "Blade Runner 2049, Drive ve La La Land filmleriyle modern sinemanın en çok yönlü başrol oyuncularından biri.", "🏆 3 Oscar Adaylığı, 1 Altın Küre"),
    "Song Kang-ho": (1967, "Güney Kore", "Parazit ve İhtiyar Delikanlı yönetmenleriyle çalışmış, Cannes Film Festivali'nde En İyi Erkek Oyuncu ödülü kazanan Güney Koreli usta aktör.", "🏆 Cannes En İyi Erkek Oyuncu Ödülü"),
    "Joaquin Phoenix": (1974, "ABD", "Joker filmindeki Arthur Fleck ve Gladyatör filmindeki Commodus performanslarıyla metod oyunculuğunun zirvesindeki isimlerden.", "🏆 1 Oscar Ödülü (Joker), 2 Altın Küre"),
    "Çetin Tekindor": (1945, "Türkiye", "Babam ve Oğlum filmindeki Hüseyin Efendi rolüyle milyonları duygulandıran, Türk tiyatro ve sinemasının duayen ismi.", "🏆 SİYAD & Sadri Alışık En İyi Erkek Oyuncu"),
    "Tom Hanks": (1956, "ABD", "Yeşil Yol (The Green Mile), Forrest Gump ve Er Ryan'ı Kurtarmak filmleriyle sinema tarihinin en sevilen aktörlerinden.", "🏆 2 Oscar Ödülü, 4 Altın Küre"),
    "Hugh Jackman": (1968, "Avustralya", "Prestij (The Prestige), Logan ve Sefiller filmlerindeki dramatik ve aksiyon rolleriyle tanınan Avustralyalı aktör.", "🏆 1 Oscar Adaylığı, 1 Altın Küre, 1 Tony")
}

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

    # Mevcut veritabanı için güvenli şema migrasyonu (Oyuncular tablosu sütunları)
    cur.execute("PRAGMA table_info(Oyuncular)")
    mevcut_sutunlar = [col[1] for col in cur.fetchall()]
    for sutun, tip in [("DogumYili", "INTEGER"), ("Ulke", "TEXT"), ("Biyografi", "TEXT"), ("Oduller", "TEXT")]:
        if sutun not in mevcut_sutunlar:
            cur.execute(f"ALTER TABLE Oyuncular ADD COLUMN {sutun} {tip}")

    cur.execute("SELECT COUNT(*) FROM Filmler")
    if cur.fetchone()[0] == 0:
        yonetmenler = [
            ("Christopher Nolan", "İngiltere"),
            ("Denis Villeneuve", "Kanada"),
            ("Lana & Lilly Wachowski", "ABD"),
            ("David Fincher", "ABD"),
            ("Ridley Scott", "İngiltere"),
            ("Peter Jackson", "Yeni Zelanda"),
            ("Damien Chazelle", "ABD"),
            ("Nuri Bilge Ceylan", "Türkiye"),
            ("George Miller", "Avustralya"),
            ("Bong Joon-ho", "Güney Kore"),
            ("Todd Phillips", "ABD"),
            ("Çağan Irmak", "Türkiye"),
            ("Martin Scorsese", "ABD"),
            ("Frank Darabont", "ABD")
        ]
        cur.executemany("INSERT INTO Yonetmenler (AdSoyad, Ulke) VALUES (?, ?)", yonetmenler)

        turler = [
            ("Aksiyon",), ("Macera",), ("Bilim Kurgu",), ("Dram",),
            ("Gerilim",), ("Suç",), ("Gizem",), ("Tarih",), ("Fantastik",), ("Müzik",)
        ]
        cur.executemany("INSERT INTO Turler (TurAdi) VALUES (?)", turler)

        oyuncular = [
            ("Leonardo DiCaprio",), ("Cillian Murphy",), ("Christian Bale",), ("Heath Ledger",),
            ("Matthew McConaughey",), ("Timothée Chalamet",), ("Keanu Reeves",), ("Brad Pitt",),
            ("Edward Norton",), ("Russell Crowe",), ("Elijah Wood",), ("Miles Teller",),
            ("J.K. Simmons",), ("Haluk Bilginer",), ("Tom Hardy",), ("Amy Adams",),
            ("Ryan Gosling",), ("Song Kang-ho",), ("Joaquin Phoenix",), ("Çetin Tekindor",),
            ("Tom Hanks",), ("Hugh Jackman",)
        ]
        cur.executemany("INSERT INTO Oyuncular (AdSoyad) VALUES (?)", oyuncular)

        filmler = [
            ("The Matrix", 1999, 136, 3, "Sıradan bir yazılımcı olan Neo, yaşadığı dünyanın makineler tarafından üretilmiş dev bir simülasyon olduğunu keşfeder.", 8.7),
            ("Fight Club", 1999, 139, 4, "Uykusuzluk çeken bir ofis çalışanı ile karizmatik sabun satıcısı Tyler Durden'ın yeraltı dövüş kulübü kurması.", 8.8),
            ("The Green Mile", 1999, 189, 14, "İdam mahkumlarının tutulduğu koğuşta görevli bir gardiyanın doğaüstü iyileştirme gücüne sahip bir mahkumla tanışması.", 8.6),
            ("Gladiator", 2000, 155, 5, "İhanete uğrayıp ailesi katledilen Romalı general Maximus'un arenada gladyatör olarak imparatora karşı yükselişi.", 8.5),
            ("Yüzüklerin Efendisi: Kralın Dönüşü", 2003, 201, 6, "Orta Dünya'nın kaderini belirleyecek büyük savaşta Frodo ve Sam'in Tek Yüzük'ü Hüküm Dağı'na ulaştırma mücadelesi.", 9.0),
            ("Babam ve Oğlum", 2005, 112, 12, "12 Eylül darbesinin ardından küçük oğluyla birlikte Ege'deki baba ocağına dönen bir gazetecinin dokunaklı hikayesi.", 8.2),
            ("The Prestige", 2006, 130, 1, "19. yüzyıl Londra'sında iki rakip sahne sihirbazının kusursuz illüzyonu yaratmak için girdikleri saplantılı rekabet.", 8.5),
            ("The Departed", 2006, 151, 13, "Boston polis teşkilatına sızan bir mafya köstebeği ile mafyanın içine sızan gizli bir polisin kimlik savaşı.", 8.5),
            ("The Dark Knight", 2008, 152, 1, "Batman, Gotham şehrini kaosa sürükleyen anarşist suç dehası Joker ile psikolojik ve fiziksel bir savaşa girer.", 9.0),
            ("Inception", 2010, 148, 1, "Rüyaların içine girerek bilinçaltından fikir çalan uzman bir hırsızın zihin bükücü son operasyonu.", 8.8),
            ("Shutter Island", 2010, 138, 13, "1954 yılında izole bir adadaki akıl hastanesinden kaybolan bir hastayı araştıran iki federal polisin gerilimi.", 8.2),
            ("Interstellar", 2014, 169, 1, "İnsanlığın geleceğini kurtarmak için solucan deliğinden geçerek yeni yaşanabilir gezegenler arayan astronot ekibi.", 8.7),
            ("Whiplash", 2014, 106, 7, "Genç ve hırslı bir caz davulcusunun, mükemmellik uğruna sınırları zorlayan acımasız eğitmeniyle psikolojik savaşı.", 8.5),
            ("Kış Uykusu", 2014, 196, 8, "Kapadokya'da otel işleten eski tiyatro oyuncusu Aydın'ın eşi ve çevresiyle derin yüzleşmesi.", 8.0),
            ("Mad Max: Fury Road", 2015, 120, 9, "Kıyamet sonrası çorak topraklarda tiran Immortan Joe'dan kaçan Furiosa ve Max'in nefes kesen yol savaşı.", 8.1),
            ("Arrival", 2016, 116, 2, "Dünyaya inen gizemli uzay araçlarının dilini çözmekle görevlendirilen dilbilimci Louise Banks'in zaman algısını değiştiren keşfi.", 7.9),
            ("Blade Runner 2049", 2017, 164, 2, "Genç bir ödül avcısının toplum düzenini yıkabilecek uzun süredir gömülü kalmış bir sırrı ortaya çıkarması.", 8.0),
            ("Parazit", 2019, 132, 10, "İşsiz Kim ailesinin varlıklı Park ailesinin hayatına tek tek sızmasıyla başlayan sınıf çatışması ve gerilim.", 8.5),
            ("Joker", 2019, 122, 11, "Toplum tarafından dışlanan başarısız komedyen Arthur Fleck'in Gotham'ın suç ikonuna dönüşüm hikayesi.", 8.4),
            ("Oppenheimer", 2023, 180, 1, "Manhattan Projesi kapsamında ilk nükleer silahların geliştirilmesinde başrol oynayan J. Robert Oppenheimer'ın hikayesi.", 8.3),
            ("Dune: Part Two", 2024, 166, 2, "Paul Atreides, ailesini yok eden komploculara karşı intikam almak için Fremenlerle güçlerini birleştirir.", 8.5)
        ]
        cur.executemany("""
            INSERT INTO Filmler (Baslik, YayinYili, SureDakika, YonetmenID, Ozet, IMDbPuani)
            VALUES (?, ?, ?, ?, ?, ?)
        """, filmler)

        film_turleri = [
            (1, 1), (1, 3), (2, 4), (2, 5), (3, 4), (3, 9), (4, 1), (4, 2), (4, 8),
            (5, 1), (5, 2), (5, 9), (6, 4), (7, 4), (7, 5), (7, 7), (8, 4), (8, 5), (8, 6),
            (9, 1), (9, 4), (9, 6), (10, 1), (10, 2), (10, 3), (11, 5), (11, 7),
            (12, 2), (12, 3), (12, 4), (13, 4), (13, 10), (14, 4), (15, 1), (15, 2), (15, 3),
            (16, 3), (16, 4), (16, 7), (17, 3), (17, 4), (17, 7), (18, 4), (18, 5),
            (19, 4), (19, 5), (19, 6), (20, 4), (20, 8), (21, 1), (21, 2), (21, 3)
        ]
        cur.executemany("INSERT INTO FilmTurleri (FilmID, TurID) VALUES (?, ?)", film_turleri)

        film_oyunculari = [
            (1, 7), (2, 8), (2, 9), (3, 21), (4, 10), (4, 19), (5, 11), (6, 20),
            (7, 3), (7, 22), (8, 1), (9, 3), (9, 4), (10, 1), (10, 15), (11, 1),
            (12, 5), (13, 12), (13, 13), (14, 14), (15, 15), (16, 16), (17, 17),
            (18, 18), (19, 19), (20, 2), (21, 6)
        ]
        cur.executemany("INSERT INTO FilmOyunculari (FilmID, OyuncuID) VALUES (?, ?)", film_oyunculari)

        puanlamalar = [
            ("Mehmet Akıcı", 10, 9.6, "Kurgu ve görsel efektler son 30 yılın zirvesi.", "2026-11-20 14:30"),
            ("Ahmet Yılmaz", 10, 9.2, "Her izleyişte yeni bir detay yakalanıyor.", "2026-11-21 19:15"),
            ("Mehmet Akıcı", 12, 9.8, "Bilim kurgu ve duygusallığın kusursuz birleşimi.", "2026-11-22 21:00"),
            ("Zeynep Kaya", 9, 9.5, "Heath Ledger'ın Joker performansı sinema tarihine geçti.", "2026-11-23 18:40"),
            ("Mehmet Akıcı", 1, 9.4, "1999 yılında sinemada devrim yaratan başyapıt.", "2026-11-24 20:10"),
            ("Caner Demir", 6, 9.5, "Türk sinemasının en dokunaklı filmi.", "2026-11-25 16:20"),
            ("Mehmet Akıcı", 7, 9.3, "Finalindeki ters köşe hala aklımda.", "2026-11-25 23:05"),
            ("Elif Şahin", 5, 9.6, "Fantastik sinemanın tartışmasız kralı.", "2026-11-26 10:15"),
            ("Burak Öz", 13, 9.1, "Son 15 dakikası nefes aldırmıyor.", "2026-11-26 11:00"),
            ("Mehmet Akıcı", 21, 9.2, "Ses tasarımı ve çöl atmosferi muazzam.", "2026-11-26 11:20"),
            ("Selin Arslan", 2, 9.4, "Sisteme ve tüketim kültürüne en sert eleştiri.", "2026-11-26 11:45")
        ]
        cur.executemany("""
            INSERT INTO Puanlamalar (KullaniciAdi, FilmID, Puan, Yorum, Tarih)
            VALUES (?, ?, ?, ?, ?)
        """, puanlamalar)

    # Oyuncu biyografi ve ödül bilgilerini mevcut kayıtlara işle
    for ad_soyad, (d_yil, ulke, biyo, odul) in OYUNCU_PROFILLERI.items():
        cur.execute("""
            UPDATE Oyuncular
            SET DogumYili = COALESCE(DogumYili, ?),
                Ulke = COALESCE(Ulke, ?),
                Biyografi = COALESCE(Biyografi, ?),
                Oduller = COALESCE(Oduller, ?)
            WHERE AdSoyad = ?
        """, (d_yil, ulke, biyo, odul, ad_soyad))

    conn.commit()
    conn.close()

init_db()

def donem_etiketi(yil):
    if yil < 2000:
        return "90'lar Klasiği"
    elif yil < 2010:
        return "2000'ler"
    elif yil < 2020:
        return "2010'lar"
    return "2020'ler Yeni Nesil"

# --- OYUNCU DETAY POP-UP DIALOG PENCERESİ ---
@st.dialog("🎭 Oyuncu Profili & Filmografi", width="large")
def oyuncu_detay_goster(oyuncu_adi):
    d_conn = get_connection()
    oyuncu_df = pd.read_sql_query(
        "SELECT * FROM Oyuncular WHERE AdSoyad = ?",
        d_conn, params=[oyuncu_adi]
    )

    if oyuncu_df.empty:
        st.warning("Oyuncu bilgisi bulunamadı.")
        d_conn.close()
        return

    o_row = oyuncu_df.iloc[0]
    dogum = int(o_row["DogumYili"]) if pd.notna(o_row["DogumYili"]) else "Bilinmiyor"
    yas_metni = f" ({2026 - dogum} yaş)" if isinstance(dogum, int) else ""
    ulke = o_row["Ulke"] if pd.notna(o_row["Ulke"]) and o_row["Ulke"] else "Uluslararası"
    biyo = o_row["Biyografi"] if pd.notna(o_row["Biyografi"]) and o_row["Biyografi"] else "Bu oyuncu için biyografi bilgisi henüz eklenmemiştir."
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
        ORDER BY F.YayinYili DESC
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
    <h1>🎬 SİNE<span class="red-accent">SQL</span> V2 • Son 30 Yılın Sinema Arşivi & Sosyal Puanlama Platformu</h1>
    <p>1996–2026 Seçkisi • Tıklanabilir Oyuncu Profilleri & Filmografi • Canlı Yorum & Otomatik SQL Trigger | <strong>Mehmet Akıcı</strong></p>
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

    yil_araligi = st.slider("📅 Yayın Yılı Aralığı (Son 30 Yıl)", 1996, 2026, (1996, 2026))

    siralama_kriteri = st.radio(
        "📊 Sıralama Ölçütü",
        [
            "Bizim Site Puanına Göre (Yüksek → Düşük)",
            "IMDb Puanına Göre (Yüksek → Düşük)",
            "En Çok Yorum/Oy Alanlar",
            "Yayın Yılına Göre (Yeni → Eski)"
        ]
    )

    min_imdb = st.slider("⭐ Minimum IMDb Puanı", 7.0, 9.5, 7.5, 0.1)

    st.markdown("---")
    st.markdown("### 🗄️ Canlı Veritabanı Durumu")
    toplam_film = pd.read_sql_query("SELECT COUNT(*) as c FROM Filmler", conn)["c"][0]
    toplam_oyuncu = pd.read_sql_query("SELECT COUNT(*) as c FROM Oyuncular", conn)["c"][0]
    toplam_oy = pd.read_sql_query("SELECT COUNT(*) as c FROM Puanlamalar", conn)["c"][0]
    liste_sayisi = pd.read_sql_query("SELECT COUNT(*) as c FROM IzlemeListesi", conn)["c"][0]
    st.caption(f"• **Arşivdeki Film (1996–2026):** {toplam_film}")
    st.caption(f"• **Kayıtlı Oyuncu Profili:** {toplam_oyuncu}")
    st.caption(f"• **Toplam Yorum & Oy:** {toplam_oy}")
    st.caption(f"• **İzleme Listesindeki Film:** {liste_sayisi}")

# --- HIZLI TÜR BUTONLARI ---
st.markdown("**🎯 Hızlı Kategori (Alt Dal) Seçimi:**")
tur_kolonlari = st.columns(len(tum_turler))
for idx, tur_adi in enumerate(tum_turler):
    if tur_kolonlari[idx].button(tur_adi, key=f"btn_tur_{tur_adi}", use_container_width=True):
        secilen_tur = tur_adi

# --- SEKMELER ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🍿 Film Arşivi & Oyuncu Profilleri",
    "🤖 Akıllı Öneri Motoru",
    "📌 İzleme Listem",
    "➕ Yeni Film Ekle",
    "💻 SQL Sorgu Laboratuvarı"
])

# ==========================================
# SEKME 1: FİLM ARŞİVİ & TIKLANABİLİR OYUNCULAR
# ==========================================
with tab1:
    sorgu = "SELECT * FROM vw_FilmDetaylari WHERE IMDbPuani >= ? AND YayinYili BETWEEN ? AND ?"
    parametreler = [min_imdb, yil_araligi[0], yil_araligi[1]]

    if arama_metni.strip():
        sorgu += " AND (Baslik LIKE ? OR Yonetmen LIKE ? OR Oyuncular LIKE ? OR Ozet LIKE ?)"
        aranan = f"%{arama_metni.strip()}%"
        parametreler.extend([aranan, aranan, aranan, aranan])

    if secilen_tur != "Tümü":
        sorgu += " AND Turler LIKE ?"
        parametreler.append(f"%{secilen_tur}%")

    if "Site Puanına" in siralama_kriteri:
        sorgu += " ORDER BY SitePuani DESC, IMDbPuani DESC"
    elif "IMDb" in siralama_kriteri:
        sorgu += " ORDER BY IMDbPuani DESC"
    elif "En Çok Yorum" in siralama_kriteri:
        sorgu += " ORDER BY OySayisi DESC, SitePuani DESC"
    else:
        sorgu += " ORDER BY YayinYili DESC"

    filmler_df = pd.read_sql_query(sorgu, conn, params=parametreler)
    izleme_listesi_ids = set(pd.read_sql_query("SELECT FilmID FROM IzlemeListesi", conn)["FilmID"].tolist())

    st.markdown(f"#### Gösterilen Film: `{len(filmler_df)}` | Dönem: `{yil_araligi[0]}–{yil_araligi[1]}` | Kategori: `{secilen_tur}`")
    st.caption("💡 İpucu: Oyuncuların biyografisini, ödüllerini ve diğer filmlerini görmek için isimlerinin üzerine tıklayın.")

    if filmler_df.empty:
        st.warning("Seçili kriterlere uygun film bulunamadı. Sol menüden yıl aralığını veya filtreleri genişletebilirsiniz.")
    else:
        cols = st.columns(2)
        for index, row in filmler_df.iterrows():
            col = cols[index % 2]
            f_id = int(row["FilmID"])
            turler_html = "".join([f'<span class="genre-pill">{t.strip()}</span>' for t in str(row["Turler"]).split(",")])
            site_puan_gosterim = f"{row['SitePuani']:.2f} / 10" if row["SitePuani"] > 0 else "Henüz Oylanmadı"
            oyuncu_listesi = [o.strip() for o in str(row["Oyuncular"]).split(",")] if row["Oyuncular"] else []

            with col:
                st.markdown(f"""
                <div class="movie-card">
                    <div class="movie-header">
                        <span class="movie-title">{row['Baslik']} <span style="color:#71717a; font-size:0.95rem;">({row['YayinYili']})</span></span>
                        <span class="era-tag">{donem_etiketi(row['YayinYili'])}</span>
                    </div>
                    <div class="movie-meta">🎥 Yönetmen: <strong>{row['Yonetmen']}</strong> • ⏱️ {row['SureDakika']} dk • 🌍 {row['Ulke']}</div>
                    <div class="badge-row">
                        <span class="badge-imdb">⭐ IMDb: {row['IMDbPuani']}</span>
                        <span class="badge-site">🔥 Bizim Site: {site_puan_gosterim}</span>
                        <span class="badge-votes">💬 {row['OySayisi']} Oy/Yorum</span>
                    </div>
                    <div style="margin-bottom: 8px;">{turler_html}</div>
                    <div class="movie-desc">{row['Ozet']}</div>
                </div>
                """, unsafe_allow_html=True)

                # Tıklanabilir Oyuncu Butonları (Biyografi & Filmografi Pop-up Tetikleyici)
                if oyuncu_listesi:
                    o_cols = st.columns(len(oyuncu_listesi))
                    for o_idx, o_adi in enumerate(oyuncu_listesi):
                        if o_cols[o_idx].button(f"🎭 {o_adi}", key=f"actor_{f_id}_{o_idx}", use_container_width=True):
                            oyuncu_detay_goster(o_adi)

                # Kart Altı Etkileşim Çubuğu: İzleme Listesi + Canlı Yorum & Puanlama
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
# SEKME 2: AKILLI ÖNERİ MOTORU
# ==========================================
with tab2:
    st.markdown("### 🤖 İlişkisel Tür, Yönetmen & Oyuncu Tabanlı Öneri Motoru")
    st.write("Seçtiğiniz filme ortak tür sayısına, aynı yönetmen/oyuncu eşleşmesine ve puan ağırlıklarına göre SQL üzerinden en yakın filmleri önerir.")

    tum_filmler_list = pd.read_sql_query("SELECT FilmID, Baslik, YayinYili FROM Filmler ORDER BY Baslik", conn)
    secenekler = {f"{r['Baslik']} ({r['YayinYili']})": r["FilmID"] for _, r in tum_filmler_list.iterrows()}

    secilen_film_etiket = st.selectbox("🎬 Referans Filmi Seçin:", list(secenekler.keys()))
    secilen_id = secenekler[secilen_film_etiket]

    oneri_sorgusu = """
    SELECT 
        F.FilmID,
        F.Baslik,
        F.YayinYili,
        Y.AdSoyad AS Yonetmen,
        F.IMDbPuani,
        F.SitePuani,
        COUNT(DISTINCT FT2.TurID) AS OrtakTurSayisi,
        F.Ozet,
        CASE WHEN F.YonetmenID = (SELECT YonetmenID FROM Filmler WHERE FilmID = ?) THEN 14 ELSE 0 END AS YonetmenBonusu
    FROM Filmler F
    INNER JOIN FilmTurleri FT2 ON F.FilmID = FT2.FilmID
    INNER JOIN FilmTurleri FT1 ON FT2.TurID = FT1.TurID
    LEFT JOIN Yonetmenler Y ON F.YonetmenID = Y.YonetmenID
    WHERE FT1.FilmID = ? AND F.FilmID <> ?
    GROUP BY F.FilmID
    ORDER BY (COUNT(DISTINCT FT2.TurID) * 25 + YonetmenBonusu + F.IMDbPuani * 2) DESC
    LIMIT 4;
    """
    oneriler_df = pd.read_sql_query(oneri_sorgusu, conn, params=[secilen_id, secilen_id, secilen_id])

    if not oneriler_df.empty:
        st.success(f"**{secilen_film_etiket}** için veritabanı eşleşme skoruna göre önerilen filmler:")
        o_cols = st.columns(2)
        for idx, r in oneriler_df.iterrows():
            eslesme_yuzdesi = min(99, int(55 + r["OrtakTurSayisi"] * 13 + r["YonetmenBonusu"]))
            with o_cols[idx % 2]:
                st.markdown(f"""
                <div class="movie-card" style="margin-bottom:14px;">
                    <div class="movie-header">
                        <span class="movie-title">{r['Baslik']} ({r['YayinYili']})</span>
                        <span style="background:#e50914; color:#fff; padding:3px 9px; border-radius:6px; font-size:0.78rem; font-weight:800;">%{eslesme_yuzdesi} Eşleşme</span>
                    </div>
                    <div class="movie-meta">🎥 {r['Yonetmen']} • Ortak Tür: <strong>{r['OrtakTurSayisi']}</strong></div>
                    <div class="badge-row">
                        <span class="badge-imdb">⭐ IMDb: {r['IMDbPuani']}</span>
                        <span class="badge-site">🔥 Site Puanı: {r['SitePuani']:.2f}</span>
                    </div>
                    <div class="movie-desc">{r['Ozet']}</div>
                </div>
                """, unsafe_allow_html=True)

# ==========================================
# SEKME 3: İZLEME LİSTEM (WATCHLIST TABLOSU)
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
        st.info("İzleme listeniz şu an boş. **Film Arşivi** sekmesindeki kartların altından **➕ Listeme Ekle** butonuna basarak film ekleyebilirsiniz.")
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
    st.markdown("### ➕ Son 30 Yıl Arşivine Yeni Film Ekle")
    st.caption("Bu form; `Yonetmenler`, `Oyuncular`, `Filmler`, `FilmTurleri` ve `FilmOyunculari` tablolarına ilişkisel kayıt ekler.")
    with st.form("film_ekle_formu"):
        yeni_baslik = st.text_input("Film Adı", placeholder="Örn: Tenet")
        c1, c2, c3 = st.columns(3)
        yeni_yil = c1.number_input("Yayın Yılı", 1996, 2026, 2020)
        yeni_sure = c2.number_input("Süre (Dakika)", 60, 300, 150)
        yeni_imdb = c3.number_input("IMDb Puanı", 1.0, 10.0, 8.0, 0.1)
        yeni_yonetmen = st.text_input("Yönetmen Adı", placeholder="Örn: Christopher Nolan")

        oc1, oc2, oc3 = st.columns([2, 1, 1])
        yeni_oyuncu = oc1.text_input("Başrol Oyuncusu", placeholder="Örn: John David Washington")
        yeni_oyuncu_yil = oc2.number_input("Oyuncu Doğum Yılı", 1930, 2015, 1984)
        yeni_oyuncu_ulke = oc3.text_input("Oyuncu Ülkesi", placeholder="Örn: ABD")
        yeni_oyuncu_biyo = st.text_input("Oyuncu Kısa Biyografi (İsteğe Bağlı)", placeholder="Oyuncunun öne çıkan filmleri ve kariyeri...")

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
        "1. Türlere Göre Film Sayısı ve Ortalama IMDb / Site Puanları (GROUP BY)": """SELECT T.TurAdi AS Kategori, COUNT(FT.FilmID) AS FilmSayisi, ROUND(AVG(F.IMDbPuani), 2) AS Ort_IMDb, ROUND(AVG(F.SitePuani), 2) AS Ort_SitePuani
FROM Turler T
LEFT JOIN FilmTurleri FT ON T.TurID = FT.TurID
LEFT JOIN Filmler F ON FT.FilmID = F.FilmID
GROUP BY T.TurAdi
ORDER BY Ort_IMDb DESC;""",
        "2. En Çok Yorum ve Oy Alan Filmler Sıralaması": """SELECT Baslik, YayinYili, IMDbPuani, SitePuani, OySayisi
FROM Filmler
ORDER BY OySayisi DESC, SitePuani DESC;""",
        "3. Oyunculara Göre Film Kadrosu ve Biyografi Özeti (3 Tablolu JOIN)": """SELECT O.AdSoyad AS Oyuncu, O.Ulke, O.DogumYili, F.Baslik AS Film, F.YayinYili AS Yıl, Y.AdSoyad AS Yönetmen
FROM Oyuncular O
JOIN FilmOyunculari FO ON O.OyuncuID = FO.OyuncuID
JOIN Filmler F ON FO.FilmID = F.FilmID
JOIN Yonetmenler Y ON F.YonetmenID = Y.YonetmenID
ORDER BY O.AdSoyad;"""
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