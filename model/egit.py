"""Paramparça kategori modeli.

Bir harcamanın adına bakıp ("filtre kahve") kategorisini tahmin eder.

    python egit.py            eğitir, sınav sonucunu yazar, ../index.html içindeki modeli günceller
    python egit.py --deneme   eğitir ve sonucu yazar, index.html'e dokunmaz

Gerekenler: pip install numpy scikit-learn
"""
import base64, csv, random, re, sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import StratifiedKFold

KLASOR = Path(__file__).parent
KATEGORILER = ["kozmetik", "giyim", "yeme", "market", "fatura", "saglik", "uyelik", "ulasim", "diger"]
BOYUT = 8192          # her yazı 8192 sayılık bir listeye çevrilir
C = 10.0              # büyüdükçe model eğitim verisine daha sıkı uyar (çapraz doğrulamayla seçildi)
KOPYA = 3             # her örnekten kaç yazım hatalı kopya üretilsin


# 1) YAZIYI SADELEŞTİR: "Çikolata" -> "cikolata". index.html'deki sade() ile aynı olmalı.
def sade(t):
    t = t.replace("İ", "i").replace("I", "ı").lower()
    t = t.translate(str.maketrans("çğıöşüâîû", "cgiosuaiu"))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


# 2) YAZIYI SAYILARA ÇEVİR. Kelimeyi 3-5 harflik parçalara böler: "ruj" -> "_ru", "ruj", "uj_", "_ruj", "ruj_", "_ruj_"
#    Bu sayede model "ayakkabısı" görünce "ayakkabı"yı, "çiklata" görünce "çikolata"yı hatırlar.
def parcalar(yazi):
    for kelime in sade(yazi).split():
        k = "_" + kelime + "_"
        for n in range(3, 6):
            for i in range(len(k) - n + 1):
                yield k[i:i + n]


def adres(parca):
    """Her parçayı 0-8191 arası sabit bir numaraya gönderir (FNV-1a)."""
    h = 2166136261
    for harf in parca:
        h = ((h ^ ord(harf)) * 16777619) & 0xFFFFFFFF
    return h % BOYUT


def say(yazilar):
    X = np.zeros((len(yazilar), BOYUT), dtype=np.float32)
    for satir, yazi in enumerate(yazilar):
        for p in set(parcalar(yazi)):
            X[satir, adres(p)] = 1
    return X


class Model:
    """Her yerde geçen parçalar ("_bi") az, ayırt edici parçalar ("ruj") çok sayılır (TF-IDF),
    sonra lojistik regresyon her kategori için bir puan hesaplar."""

    def fit(self, yazilar, etiketler, c=C):
        yazilar, etiketler = cogalt(yazilar, etiketler)
        X = say(yazilar)
        idf = np.log((1 + len(X)) / (1 + X.sum(0))) + 1
        self.idf = np.round(idf / idf.max() * 255)               # 0-255 arası tam sayı: uygulamadakiyle birebir aynı
        self.lr = LogisticRegression(C=c, max_iter=3000).fit(self.cevir(X), etiketler)
        return self

    def cevir(self, X):
        X = X * self.idf
        u = np.linalg.norm(X, axis=1, keepdims=True)
        return X / np.where(u == 0, 1, u)

    def olasilik(self, yazilar):
        return self.lr.predict_proba(self.cevir(say(yazilar)))


# 3) YAZIM HATALI KOPYALAR ÜRET: model hatalı yazılmış kelimeleri de görsün.
def boz(yazi):
    yerler = [i for i, h in enumerate(yazi) if h != " "]
    if len(yerler) < 6:
        return None
    i = random.choice(yerler[1:-1])
    if random.random() < 0.6:
        return yazi[:i] + yazi[i + 1:]                          # harf düşür
    return yazi[:i] + yazi[i + 1] + yazi[i] + yazi[i + 2:]      # iki harfin yerini değiştir


def cogalt(yazilar, etiketler):
    random.seed(7)                                               # her çalıştırmada aynı sonuç çıksın
    X, y = list(yazilar), list(etiketler)
    for yazi, e in zip(yazilar, etiketler):
        for b in sorted({boz(yazi) for _ in range(KOPYA)} - {None}):
            X.append(b); y.append(e)
    return X, y


def oku(ad):
    with open(KLASOR / ad, encoding="utf-8-sig") as f:
        s = list(csv.DictReader(f))
    return [x["yazi"] for x in s], np.array([KATEGORILER.index(x["kategori"]) for x in s])


def capraz(yazilar, y, c=C):
    """Eğitim verisini 5'e böl; her seferinde 4 parçayla eğit, kalan parçada dene."""
    olasilik = np.zeros((len(y), len(KATEGORILER)))
    for e, t in StratifiedKFold(5, shuffle=True, random_state=0).split(yazilar, y):
        m = Model().fit([yazilar[i] for i in e], y[e], c)
        olasilik[t] = m.olasilik([yazilar[i] for i in t])
    return olasilik


# 4) MODELİ UYGULAMAYA YAZ: sayılar -127..127 arasına yuvarlanır ki dosya küçük kalsın.
def paketle(m):
    W = np.hstack([m.lr.coef_, m.lr.intercept_[:, None]])
    olcek = np.abs(W).max() / 127
    return olcek, np.round(W / olcek).astype(np.int8)


def uygulamaya_yaz(m, dosya):
    olcek, W = paketle(m)
    b64 = lambda x: base64.b64encode(x.tobytes()).decode()
    satir = 'const MODEL = {boyut:%d, olcek:%.6f, idf:"%s", agirlik:"%s"};' % (BOYUT, olcek, b64(m.idf.astype(np.uint8)), b64(W))
    html = dosya.read_text(encoding="utf-8")
    yeni, n = re.subn(r"const MODEL = \{.*?\};", lambda _: satir, html, count=1)
    if n != 1:
        sys.exit("index.html içinde 'const MODEL = ' satırı bulunamadı, dosya değiştirilmedi.")
    dosya.write_bytes(yeni.encode("utf-8"))


if __name__ == "__main__":
    yazilar, y = oku("veri.csv")
    s_yazilar, s_y = oku("sinav.csv")
    print(f"Eğitim: {len(yazilar)} örnek, sınav: {len(s_yazilar)} örnek (modelin hiç görmediği)")

    print(f"Çapraz doğrulama: %{100 * (capraz(yazilar, y).argmax(1) == y).mean():.1f}")
    model = Model().fit(yazilar, y)
    olasilik = model.olasilik(s_yazilar)
    tahmin = olasilik.argmax(1)
    print(f"Sınav: %{100 * (tahmin == s_y).mean():.1f}")

    print("\nSınavda yanılınanlar:")
    for i in np.flatnonzero(tahmin != s_y):
        print(f"  {s_yazilar[i]}: {KATEGORILER[tahmin[i]]} dedi, doğrusu {KATEGORILER[s_y[i]]} (%{100 * olasilik[i].max():.0f} emin)")

    print("\nHangi kategori hangisiyle karışıyor? (satır: doğru, sütun: tahmin)")
    print(" " * 9 + " ".join(k[:5].rjust(5) for k in KATEGORILER))
    for k, satir in zip(KATEGORILER, confusion_matrix(s_y, tahmin, labels=range(len(KATEGORILER)))):
        print(k.ljust(9) + " ".join(str(v).rjust(5) for v in satir))

    if "--deneme" not in sys.argv:
        uygulamaya_yaz(model, KLASOR.parent / "index.html")
        print("\nindex.html güncellendi.")
