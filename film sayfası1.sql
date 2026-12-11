-- 1. VERÝTABANINI OLUÞTURMA VE SEÇME
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'FilmOneriDB')
BEGIN
    CREATE DATABASE FilmOneriDB;
END
GO

USE FilmOneriDB;
GO

-- 2. TABLOLAR (3NF ÝLÝÞKÝSEL MÝMARÝ)

-- Kullanýcýlar Tablosu
CREATE TABLE Kullanicilar (
    KullaniciID INT IDENTITY(1,1) PRIMARY KEY,
    KullaniciAdi NVARCHAR(50) NOT NULL UNIQUE,
    Eposta NVARCHAR(100) NOT NULL UNIQUE,
    KayitTarihi DATETIME DEFAULT GETDATE()
);

-- Yönetmenler Tablosu
CREATE TABLE Yonetmenler (
    YonetmenID INT IDENTITY(1,1) PRIMARY KEY,
    AdSoyad NVARCHAR(100) NOT NULL,
    Ulke NVARCHAR(50)
);

-- Türler Tablosu
CREATE TABLE Turler (
    TurID INT IDENTITY(1,1) PRIMARY KEY,
    TurAdi NVARCHAR(50) NOT NULL UNIQUE
);

-- Filmler Tablosu
CREATE TABLE Filmler (
    FilmID INT IDENTITY(1,1) PRIMARY KEY,
    Baslik NVARCHAR(150) NOT NULL,
    YayinYili INT CHECK (YayinYili >= 1900 AND YayinYili <= 2030),
    SureDakika INT,
    YonetmenID INT FOREIGN KEY REFERENCES Yonetmenler(YonetmenID),
    Ozet NVARCHAR(500),
    IMDbPuani DECIMAL(3,1),
    KullaniciOrtalamaPuani DECIMAL(3,2) DEFAULT 0.00
);

-- Film - Tür Ýliþki Tablosu (Many-to-Many)
CREATE TABLE FilmTurleri (
    FilmID INT FOREIGN KEY REFERENCES Filmler(FilmID) ON DELETE CASCADE,
    TurID INT FOREIGN KEY REFERENCES Turler(TurID) ON DELETE CASCADE,
    PRIMARY KEY (FilmID, TurID)
);

-- Kullanýcý Puanlarý ve Ýzleme Geçmiþi
CREATE TABLE Puanlamalar (
    PuanID INT IDENTITY(1,1) PRIMARY KEY,
    KullaniciID INT FOREIGN KEY REFERENCES Kullanicilar(KullaniciID) ON DELETE CASCADE,
    FilmID INT FOREIGN KEY REFERENCES Filmler(FilmID) ON DELETE CASCADE,
    Puan DECIMAL(3,1) CHECK (Puan >= 1.0 AND Puan <= 10.0),
    Yorum NVARCHAR(300),
    PuanTarihi DATETIME DEFAULT GETDATE(),
    CONSTRAINT UQ_KullaniciFilm UNIQUE (KullaniciID, FilmID) -- Bir kullanýcý ayný filme 1 kez puan verebilir
);
GO

-- 3. TRIGGER (TETÝKLEYÝCÝ): Yeni puan eklendiðinde/güncellendiðinde filmin ortalama puanýný otomatik hesaplar
CREATE TRIGGER trg_OrtalamaPuanGuncelle
ON Puanlamalar
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE F
    SET F.KullaniciOrtalamaPuani = ISNULL((
        SELECT AVG(CAST(P.Puan AS DECIMAL(3,2)))
        FROM Puanlamalar P
        WHERE P.FilmID = F.FilmID
    ), 0.00)
    FROM Filmler F
    WHERE F.FilmID IN (
        SELECT FilmID FROM inserted
        UNION
        SELECT FilmID FROM deleted
    );
END;
GO

-- 4. VIEW (GÖRÜNÜM): Filmleri yönetmen ve türleriyle birlikte tek tabloda birleþtirir
CREATE VIEW vw_FilmDetaylari AS
SELECT 
    F.FilmID,
    F.Baslik,
    F.YayinYili,
    F.SureDakika,
    Y.AdSoyad AS Yonetmen,
    F.IMDbPuani,
    F.KullaniciOrtalamaPuani,
    STRING_AGG(T.TurAdi, ', ') AS Turler,
    F.Ozet
FROM Filmler F
LEFT JOIN Yonetmenler Y ON F.YonetmenID = Y.YonetmenID
LEFT JOIN FilmTurleri FT ON F.FilmID = FT.FilmID
LEFT JOIN Turler T ON FT.TurID = T.TurID
GROUP BY F.FilmID, F.Baslik, F.YayinYili, F.SureDakika, Y.AdSoyad, F.IMDbPuani, F.KullaniciOrtalamaPuani, F.Ozet;
GO

-- 5. STORED PROCEDURE (SAKLI YORDAM): Seçilen bir filme ortak tür sayýsýna ve puana göre benzer filmleri önerir
CREATE PROCEDURE sp_BenzerFilmleriOner
    @SecilenFilmID INT,
    @OneriSayisi INT = 5
AS
BEGIN
    SET NOCOUNT ON;

    SELECT TOP (@OneriSayisi)
        F.FilmID,
        F.Baslik,
        F.YayinYili,
        Y.AdSoyad AS Yonetmen,
        F.IMDbPuani,
        COUNT(FT2.TurID) AS OrtakTurSayisi,
        (COUNT(FT2.TurID) * 20 + F.IMDbPuani * 5) AS EslesmeSkoru
    FROM Filmler F
    INNER JOIN FilmTurleri FT2 ON F.FilmID = FT2.FilmID
    INNER JOIN FilmTurleri FT1 ON FT2.TurID = FT1.TurID
    LEFT JOIN Yonetmenler Y ON F.YonetmenID = Y.YonetmenID
    WHERE FT1.FilmID = @SecilenFilmID 
      AND F.FilmID <> @SecilenFilmID
    GROUP BY F.FilmID, F.Baslik, F.YayinYili, Y.AdSoyad, F.IMDbPuani
    ORDER BY OrtakTurSayisi DESC, F.IMDbPuani DESC;
END;
GO

-- 6. ÖRNEK VERÝLERÝN EKLENMESÝ
INSERT INTO Yonetmenler (AdSoyad, Ulke) VALUES
('Christopher Nolan', 'Ýngiltere'),
('Nuri Bilge Ceylan', 'Türkiye'),
('Denis Villeneuve', 'Kanada'),
('Quentin Tarantino', 'ABD'),
('Bong Joon-ho', 'Güney Kore'),
('Çaðan Irmak', 'Türkiye');

INSERT INTO Turler (TurAdi) VALUES
('Bilim Kurgu'), ('Dram'), ('Gerilim'), ('Aksiyon'), ('Suç'), ('Gizem'), ('Macera');

INSERT INTO Filmler (Baslik, YayinYili, SureDakika, YonetmenID, Ozet, IMDbPuani) VALUES
('Inception', 2010, 148, 1, 'Rüyalarýn içine girerek bilinçaltýndan bilgi çalan bir hýrsýzýn hikayesi.', 8.8),
('Interstellar', 2014, 169, 1, 'Ýnsanlýðýn kurtuluþu için solucan deliðinden geçen bir grup astronotun yolculuðu.', 8.7),
('Dune: Part Two', 2024, 166, 3, 'Paul Atreides, ailesini yok edenlere karþý Fremenlerle birleþir.', 8.5),
('Kýþ Uykusu', 2014, 196, 2, 'Kapadokya''da otel iþleten eski bir tiyatrocunun çevresiyle yüzleþmesi.', 8.0),
('Pulp Fiction', 1994, 154, 4, 'Los Angeles yeraltý dünyasýnda kesiþen suç hikayeleri.', 8.9),
('Parazit', 2019, 132, 5, 'Fakir Kim ailesinin zengin Park ailesinin hayatýna sýzma hikayesi.', 8.5),
('Babam ve Oðlum', 2005, 112, 6, '12 Eylül darbesi sonrasý Ege''deki baba ocaðýna dönen bir gazetecinin dramý.', 8.2),
('The Dark Knight', 2008, 152, 1, 'Batman, Gotham þehrini kaosa sürükleyen Joker ile karþý karþýya gelir.', 9.0);

-- Film - Tür Eþleþtirmeleri
INSERT INTO FilmTurleri (FilmID, TurID) VALUES
(1, 1), (1, 4), (1, 7), -- Inception: Bilim Kurgu, Aksiyon, Macera
(2, 1), (2, 2), (2, 7), -- Interstellar: Bilim Kurgu, Dram, Macera
(3, 1), (3, 4), (3, 7), -- Dune 2: Bilim Kurgu, Aksiyon, Macera
(4, 2),                 -- Kýþ Uykusu: Dram
(5, 2), (5, 5),         -- Pulp Fiction: Dram, Suç
(6, 2), (6, 3),         -- Parazit: Dram, Gerilim
(7, 2),                 -- Babam ve Oðlum: Dram
(8, 4), (8, 5), (8, 2); -- The Dark Knight: Aksiyon, Suç, Dram

-- Kullanýcýlar ve Puanlamalar (Trigger otomatik çalýþacak)
INSERT INTO Kullanicilar (KullaniciAdi, Eposta) VALUES
('mehmet_akici', 'mehmet@ornek.com'),
('ahmet_yilmaz', 'ahmet@ornek.com');

INSERT INTO Puanlamalar (KullaniciID, FilmID, Puan, Yorum) VALUES
(1, 1, 9.5, 'Kurgu ve müzikler efsane.'),
(2, 1, 9.0, 'Birden fazla kez izlenmeli.'),
(1, 2, 9.8, 'Bilim kurgunun zirvesi.'),
(1, 7, 9.2, 'Her izlediðimde duygulandýrýyor.');
GO

-- 7. TEST SORGULARI
SELECT * FROM vw_FilmDetaylari;
EXEC sp_BenzerFilmleriOner @SecilenFilmID = 1, @OneriSayisi = 3;