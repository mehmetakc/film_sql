import sqlite3
import pandas as pd
import json

DB_PATH = "film_oneri_v2.db"

# Açık kaynak TMDb 5000 veri seti bağlantıları
MOVIES_URL = "https://raw.githubusercontent.com/sundeepblue/movie_recommender_metadata/master/tmdb_5000_movies.csv"
CREDITS_URL = "https://raw.githubusercontent.com/sundeepblue/movie_recommender_metadata/master/tmdb_5000_credits.csv"

TUR_CEVIRI = {
    "Action": "Aksiyon",
    "Adventure": "Macera",
    "Science Fiction": "Bilim Kurgu",
    "Drama": "Dram",
    "Thriller": "Gerilim",
    "Crime": "Suç",
    "Mystery": "Gizem",
    "History": "Tarih",
    "Fantasy": "Fantastik",
    "Music": "Müzik",
    "Comedy": "Komedi",
    "Romance": "Romantik",
    "Horror": "Korku",
    "Animation": "Animasyon",
    "Family": "Aile",
    "War": "Savaş",
    "Western": "Western",
    "Documentary": "Belgesel"
}

def verileri_aktar():
    print("⏳ TMDb 5000 veri seti indiriliyor (yaklaşık 5-10 saniye)...")
    movies_df = pd.read_csv(MOVIES_URL)
    credits_df = pd.read_csv(CREDITS_URL)

    df = pd.merge(movies_df, credits_df, left_on="id", right_on="movie_id")
    print(f"✅ Toplam {len(df)} film kaydı indirildi. Veritabanına işleniyor...")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Performans için indeksler
    cur.executescript("""
    CREATE INDEX IF NOT EXISTS idx_filmler_yil ON Filmler(YayinYili);
    CREATE INDEX IF NOT EXISTS idx_filmler_imdb ON Filmler(IMDbPuani);
    CREATE INDEX IF NOT EXISTS idx_filmturleri_film ON FilmTurleri(FilmID);
    CREATE INDEX IF NOT EXISTS idx_filmoyunculari_film ON FilmOyunculari(FilmID);
    """)

    # Mevcut kayıtları önbelleğe al (hızlı aktarım için)
    cur.execute("SELECT AdSoyad, YonetmenID FROM Yonetmenler")
    yonetmen_map = dict(cur.fetchall())

    cur.execute("SELECT TurAdi, TurID FROM Turler")
    tur_map = dict(cur.fetchall())

    cur.execute("SELECT AdSoyad, OyuncuID FROM Oyuncular")
    oyuncu_map = dict(cur.fetchall())

    cur.execute("SELECT Baslik FROM Filmler")
    mevcut_filmler = {row[0] for row in cur.fetchall()}

    eklenen_sayisi = 0

    for _, row in df.iterrows():
        baslik = str(row["title_x"]).strip()
        if not baslik or baslik == "nan" or baslik in mevcut_filmler:
            continue

        # Yayın yılı
        tarih = str(row["release_date"])
        try:
            yil = int(tarih.split("-")[0]) if "-" in tarih else 2000
        except ValueError:
            yil = 2000

        # Süre ve IMDb Puanı
        sure = int(row["runtime"]) if pd.notna(row["runtime"]) and row["runtime"] > 0 else 110
        imdb = round(float(row["vote_average"]), 1) if pd.notna(row["vote_average"]) and row["vote_average"] > 0 else 6.5
        ozet = str(row["overview"]).strip() if pd.notna(row["overview"]) and str(row["overview"]).strip() else "Özet bilgisi bulunmuyor."

        # Yönetmeni bul (crew JSON içinden Director)
        yonetmen_adi = "Bilinmeyen Yönetmen"
        try:
            crew_list = json.loads(row["crew"])
            for person in crew_list:
                if person.get("job") == "Director":
                    yonetmen_adi = person.get("name", "Bilinmeyen Yönetmen").strip()
                    break
        except Exception:
            pass

        if yonetmen_adi not in yonetmen_map:
            cur.execute("INSERT OR IGNORE INTO Yonetmenler (AdSoyad, Ulke) VALUES (?, ?)", (yonetmen_adi, "Uluslararası"))
            cur.execute("SELECT YonetmenID FROM Yonetmenler WHERE AdSoyad = ?", (yonetmen_adi,))
            yonetmen_map[yonetmen_adi] = cur.fetchone()[0]
        yon_id = yonetmen_map[yonetmen_adi]

        # Filmi ekle
        try:
            cur.execute("""
                INSERT INTO Filmler (Baslik, YayinYili, SureDakika, YonetmenID, Ozet, IMDbPuani)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (baslik, yil, sure, yon_id, ozet, imdb))
            film_id = cur.lastrowid
            mevcut_filmler.add(baslik)
            eklenen_sayisi += 1
        except sqlite3.IntegrityError:
            continue

        # Türleri ekle
        try:
            genres = json.loads(row["genres"])
            for g in genres:
                en_tur = g.get("name", "")
                tr_tur = TUR_CEVIRI.get(en_tur, en_tur)
                if not tr_tur:
                    continue
                if tr_tur not in tur_map:
                    cur.execute("INSERT OR IGNORE INTO Turler (TurAdi) VALUES (?)", (tr_tur,))
                    cur.execute("SELECT TurID FROM Turler WHERE TurAdi = ?", (tr_tur,))
                    tur_map[tr_tur] = cur.fetchone()[0]
                cur.execute("INSERT OR IGNORE INTO FilmTurleri (FilmID, TurID) VALUES (?, ?)", (film_id, tur_map[tr_tur]))
        except Exception:
            pass

        # İlk 3 Başrol Oyuncusunu ekle
        try:
            cast_list = json.loads(row["cast"])[:3]
            for c_person in cast_list:
                oyuncu_adi = c_person.get("name", "").strip()
                if not oyuncu_adi:
                    continue
                if oyuncu_adi not in oyuncu_map:
                    cur.execute("INSERT OR IGNORE INTO Oyuncular (AdSoyad) VALUES (?)", (oyuncu_adi,))
                    cur.execute("SELECT OyuncuID FROM Oyuncular WHERE AdSoyad = ?", (oyuncu_adi,))
                    oyuncu_map[oyuncu_adi] = cur.fetchone()[0]
                cur.execute("INSERT OR IGNORE INTO FilmOyunculari (FilmID, OyuncuID) VALUES (?, ?)", (film_id, oyuncu_map[oyuncu_adi]))
        except Exception:
            pass

    conn.commit()
    cur.execute("SELECT COUNT(*) FROM Filmler")
    toplam = cur.fetchone()[0]
    conn.close()
    print(f"🎉 İşlem tamamlandı! Yeni eklenen: {eklenen_sayisi} | Toplam arşivdeki film: {toplam}")

if __name__ == "__main__":
    verileri_aktar()