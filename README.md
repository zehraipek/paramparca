# Paramparça

**Ay sonunda "o kadar parayı neye harcadım?" diyenler için harcama takip uygulaması.**

**[Uygulamayı aç](https://zehraipek.github.io/paramparca/)** (telefonda açıp "Ana Ekrana Ekle" de)

![Paramparça ekranları: aylık rapor, "Değdi mi?" soruları, takvim ve koyu tema](ekran-goruntuleri.png)

> **In English:** Paramparça ("shattered", and also "my money in pieces" in Turkish) is a free, offline-first expense tracker. You type `kahve 120` (coffee 120), a small text classifier running on your phone picks the category, and your monthly spending breaks into pieces like a coin. The next morning it asks whether each purchase was worth it. No account, no server, your data never leaves your device.

## Neden yaptım?

Çok para harcayan biriyim: internet alışverişi, kozmetik, faturalar, dijital üyelikler derken ay sonunda hep "o kadar parayı neye harcadım?" diyordum. Bunu bana açıkça gösteren bir uygulama istedim, yapmaya karar verdim. Şu an ben ve ailem kullanıyoruz.

## Ne yapıyor?

- **Hızlı giriş:** `kahve 120` yazman yeterli. Kategoriyi kendisi bulur, `çiklata` gibi yazım hatalarını da anlar.
- **Parçalanan para:** Harcamaların bir madeni para gibi kategorilere bölünür. En büyük parça, en çok harcadığın yer.
- **Değdi mi?** Aldıklarını ertesi sabah tek tek sorar. "Değmedi" dediklerin paranın içinde koyulaşır. Böylece sadece neye harcadığını değil, neye pişman olduğunu da görürsün.
- **Spotify gibi özet:** Gün, hafta ve ay sonunda dokundukça ilerleyen bir özet hazırlanır: toplam, en büyük parça, en çok harcadığın gün, en sık aldığın şey ve "değmedi" dediklerin. Son sayfası Instagram hikâyesine paylaşılabilir.
- **Gün, hafta, ay raporu ve takvim:** Her günün üstünde o günün toplamı yazar.
- **Her ay tekrarlayanlar:** Üyelikler ve faturalar otomatik eklenebilir.
- **Dört renk, desenli ya da düz.** İnternet yokken de açılır.

## Kategoriyi nasıl buluyor?

İki yöntem birlikte çalışıyor. Önce küçük bir kelime listesine bakıyor. Kelimeyi tanımazsa **kendi eğittiğimiz model** devreye giriyor.

Model, kelimeleri 3-5 harflik parçalara bölüyor (TF-IDF) ve lojistik regresyonla 9 kategoriden birini seçiyor. Python'da eğitiliyor, sonra ağırlıkları küçültülüp uygulamanın içine yazılıyor. Tahmin tamamen telefonda yapılıyor.

Modelin eğitimde hiç görmediği 144 harcamalık sınavda sonuçlar:

| Yöntem | Doğru tahmin |
|---|---|
| Sadece kelime listesi | %57 |
| Sadece model | %72 |
| **İkisi birlikte (uygulamadaki)** | **%75** |

**Sınırları:** Eğitim verisi 1137 örnekten oluşuyor. Eğitim ve sınav listeleri gerçek kullanıcı kayıtlarından gelmiyor, Claude tarafından hazırlandı. O yüzden gerçek hayattaki sonuç farklı çıkabilir. Eğitim verisiyle yapılan 5 parçalı çapraz doğrulamada model tek başına %49 doğru bildi, yani hiç benzerini görmediği kelimelerde zorlanıyor. Yanlış tahmini düzeltince uygulama onu hatırlıyor.

### Modeli yeniden eğitmek

```bash
pip install numpy scikit-learn
python model/egit.py
```

`model/veri.csv` dosyasına yeni örnek ekleyip bu komutu çalıştırınca model yeniden eğitilir, sınav sonucu yazılır ve `index.html` güncellenir.

## Verilerin

Hesap yok, sunucu yok. Yazdığın her şey sadece kendi cihazında durur. Telefon değiştirmeden önce uygulamanın altındaki **Yedek al** ile kayıtlarını sakla.

## Dosyalar

| Dosya | Ne işe yarıyor? |
|---|---|
| `index.html` | Uygulamanın tamamı: tasarım, hesaplar ve model |
| `sw.js` | İnternet yokken açılmasını sağlar |
| `manifest.json`, `icon.png` | Telefonda ikonuyla uygulama gibi görünmesini sağlar |
| `model/egit.py` | Modeli eğitir ve sınar |
| `model/veri.csv`, `model/sinav.csv` | Eğitim ve sınav örnekleri |

Kullanılanlar: HTML, CSS, JavaScript (hazır kütüphane yok), Python, scikit-learn, GitHub Pages.

## Sırada ne var?

- Gerçek kullanımdan gelen kelimelerle modeli geliştirmek
- Akşam 22.00'de harcama hatırlatması ve "özetin hazır" bildirimi
- Altın, dolar ve euro için birikim bölümü

## Nasıl yapıldı?

Fikir, ürün kararları ve kullanıcı denemeleri bana ait. Kod Claude ile yazıldı.

Zehra İpek, Kocaeli Üniversitesi Yapay Zekâ ve Makine Öğrenmesi
