"""
KRİPTOGRAM - ARAYÜZLÜ SÜRÜM (Tkinter)
-------------------------------------
Oyun mantığı (şifre üretme, puan, skor kaydı, söz havuzu) main.py dosyasında durur.
Bu dosya yalnızca pencere/arayüz katmanıdır ve main.py'yi içe aktararak kullanır.

Çalıştırmak için (arayuz.py ve main.py AYNI klasörde olmalı):
    python arayuz.py

Not: Tkinter, Python/Anaconda ile birlikte gelir; ek kurulum gerekmez.
Jupyter Notebook içinde değil, terminalden (Anaconda Prompt) veya Spyder/VS Code'dan çalıştırın.

Kullanım:
  - Bir harf kutusuna tıkla (aynı şifreli harfin tüm kutuları seçilir).
  - Klavyeden harfi yaz veya ekrandaki harf tuşlarına tıkla.
  - Backspace / Delete: seçili harfin atamasını sil.
  - Sol / Sağ ok: bir önceki / sonraki şifreli harfe geç.
  - Sıfırla düğmesi: yaptığın tüm atamaları siler (ceza yok).
  - Oyuncu adı açılışta bir kez sorulur; ana menüden değiştirilebilir.
"""

import io
import math
import random
import sys
import time
import tkinter as tk
from collections import Counter
from contextlib import redirect_stdout
from tkinter import messagebox

try:
    import main as oyun
except ImportError:
    print("HATA: main.py bulunamadı. arayuz.py ile main.py aynı klasörde olmalı.")
    raise SystemExit(1)

# ----------------------------------------------------------------------
# GÖRÜNÜM AYARLARI
# ----------------------------------------------------------------------

FONT = "Segoe UI"

ARKA = "#12141c"        # pencere zemini
PANEL = "#1b1e2b"       # üst çubuk, kartlar
PANEL2 = "#262a3b"      # düğmeler
HUCRE = "#232739"       # harf kutusu
SECILI = "#3a4a85"      # seçili harf kutusu
HOVER = "#343a55"       # düğme üzerine gelince
VURGU = "#6c8cff"       # ana vurgu rengi
YAZI = "#eceef7"
SOLUK = "#8b91a8"
IYI = "#4cd7a0"         # doğru / başarı
ALTIN = "#ffcc66"       # ipucuyla açılan harfler
UYARI = "#ffb347"
KOTU = "#ff6b6b"

ZORLUK_RENKLERI = {"Kolay": IYI, "Orta": ALTIN, "Zor": KOTU}

# Harf kutusu boyutları, büyükten küçüğe: (genişlik, yükseklik, üst yazı, alt yazı)
# Söz uzadıkça sığması için sırayla daha küçük boyut denenir.
KUTU_BOYUTLARI = [
    (46, 66, 10, 22),
    (40, 60, 9, 19),
    (34, 54, 9, 16),
    (30, 48, 8, 14),
    (26, 42, 8, 12),
    (22, 36, 7, 11),
]

# Pencere / görev çubuğu simgesi (64x64 PNG, base64). Ayrı dosya gerekmez.
SIMGE_PNG = (
    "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"
)


# ----------------------------------------------------------------------
# ÖZEL DÜĞME
# ----------------------------------------------------------------------

class Dugme(tk.Label):
    """Her işletim sisteminde aynı görünen, üzerine gelince renk değiştiren düğme."""

    def __init__(self, ana, metin, komut, bg=PANEL2, fg=YAZI, hover=HOVER,
                 font=None, padx=18, pady=9, genislik=None):
        secenekler = dict(text=metin, bg=bg, fg=fg, font=font or (FONT, 11, "bold"),
                          padx=padx, pady=pady, cursor="hand2")
        if genislik is not None:
            secenekler["width"] = genislik
        super().__init__(ana, **secenekler)
        self.komut = komut
        self.normal = bg
        self.hover = hover
        self.bind("<Enter>", lambda e: self.config(bg=self.hover))
        self.bind("<Leave>", lambda e: self.config(bg=self.normal))
        self.bind("<Button-1>", lambda e: self.komut())

    def renk(self, bg, fg):
        """Düğmenin normal rengini değiştirir."""
        self.normal = bg
        self.config(bg=bg, fg=fg)


# ----------------------------------------------------------------------
# KATEGORİ SİMGELERİ (Canvas ile çizilir, ayrı resim dosyası gerekmez)
# ----------------------------------------------------------------------

def _cizgi(c, *noktalar, r, g=2.5):
    c.create_line(*noktalar, fill=r, width=g, capstyle="round", joinstyle="round")


def _kapali(c, *noktalar, r, g=2.5):
    c.create_polygon(*noktalar, outline=r, fill="", width=g, joinstyle="round")


def ikon_atasozu(c, r):          # konuşma balonu
    _kapali(c, 6, 8, 38, 8, 38, 28, 25, 28, 15, 37, 16, 28, 6, 28, r=r)
    _cizgi(c, 16, 15, 14, 21, r=r, g=3.5)
    _cizgi(c, 25, 15, 23, 21, r=r, g=3.5)


def ikon_kamera(c, r):           # sinema kamerası
    c.create_oval(8, 3, 21, 16, outline=r, width=2.5)
    c.create_oval(22, 3, 35, 16, outline=r, width=2.5)
    c.create_rectangle(5, 18, 30, 37, outline=r, width=2.5)
    _kapali(c, 30, 24, 40, 19, 40, 36, 30, 31, r=r)


def ikon_tv(c, r):               # televizyon
    c.create_rectangle(5, 13, 39, 36, outline=r, width=2.5)
    _cizgi(c, 14, 4, 22, 13, 30, 4, r=r)
    _cizgi(c, 14, 41, 30, 41, r=r)
    _cizgi(c, 11, 19, 11, 28, r=r)


def ikon_kitap(c, r):            # açık kitap
    _kapali(c, 4, 10, 22, 14, 22, 38, 4, 34, r=r)
    _kapali(c, 40, 10, 22, 14, 22, 38, 40, 34, r=r)
    _cizgi(c, 9, 19, 17, 21, r=r)
    _cizgi(c, 9, 26, 17, 28, r=r)
    _cizgi(c, 27, 21, 35, 19, r=r)
    _cizgi(c, 27, 28, 35, 26, r=r)


def ikon_tuy(c, r):              # tüy kalem (şiir)
    _kapali(c, 38, 5, 26, 6, 16, 13, 12, 24, 15, 29, 25, 27, 33, 18, r=r)
    _cizgi(c, 6, 40, 29, 19, r=r)


def ikon_tapinak(c, r):          # antik tapınak (felsefe)
    _kapali(c, 22, 5, 40, 15, 4, 15, r=r)
    for x in (10, 18, 26, 34):
        _cizgi(c, x, 19, x, 33, r=r)
    _cizgi(c, 5, 37, 39, 37, r=r, g=3.5)


def ikon_buyume(c, r):           # yükselen sütunlar ve ok (kişisel gelişim)
    c.create_rectangle(6, 28, 14, 38, outline=r, width=2.5)
    c.create_rectangle(18, 21, 26, 38, outline=r, width=2.5)
    c.create_rectangle(30, 14, 38, 38, outline=r, width=2.5)
    c.create_line(5, 17, 20, 6, fill=r, width=2.5, capstyle="round",
                  arrow="last", arrowshape=(9, 11, 4))


def ikon_simsek(c, r):           # şimşek (mitoloji)
    _kapali(c, 27, 3, 11, 24, 21, 24, 16, 41, 35, 17, 25, 17, 31, 3, r=r)


def ikon_kumanda(c, r):          # oyun kumandası
    _kapali(c, 8, 14, 36, 14, 41, 31, 37, 37, 29, 31, 15, 31, 7, 37, 3, 31, r=r)
    _cizgi(c, 13, 19, 13, 27, r=r)
    _cizgi(c, 9, 23, 17, 23, r=r)
    c.create_oval(27, 18, 32, 23, outline=r, width=2.5)
    c.create_oval(32, 23, 37, 28, outline=r, width=2.5)


def ikon_nota(c, r):             # müzik notası
    c.create_oval(8, 28, 18, 36, outline=r, width=2.5)
    c.create_oval(26, 24, 36, 32, outline=r, width=2.5)
    _cizgi(c, 17, 31, 17, 10, r=r)
    _cizgi(c, 35, 27, 35, 6, r=r)
    _cizgi(c, 17, 10, 35, 6, r=r, g=4)


def ikon_kumsaati(c, r):         # kum saati (bilim & tarih)
    _kapali(c, 10, 5, 34, 5, 22, 22, r=r)
    _kapali(c, 22, 22, 34, 39, 10, 39, r=r)
    _cizgi(c, 8, 5, 36, 5, r=r, g=3.5)
    _cizgi(c, 8, 39, 36, 39, r=r, g=3.5)


def ikon_yildiz(c, r):           # yıldız (ünlü sözler / bilinmeyen kategori)
    noktalar = []
    for i in range(10):
        aci = -math.pi / 2 + i * math.pi / 5
        yaricap = 18 if i % 2 == 0 else 8
        noktalar += [22 + yaricap * math.cos(aci), 23 + yaricap * math.sin(aci)]
    _kapali(c, *noktalar, r=r)


def ikon_zar(c, r):              # zar (karışık)
    c.create_rectangle(6, 6, 38, 38, outline=r, width=2.5)
    for x, y in ((14, 14), (30, 14), (22, 22), (14, 30), (30, 30)):
        c.create_oval(x - 2.5, y - 2.5, x + 2.5, y + 2.5, fill=r, outline=r)


# Kategori adı -> (simge çizen fonksiyon, simge rengi)
KATEGORI_IKONLARI = {
    "Atasözleri": (ikon_atasozu, "#ffcc66"),
    "Film replikleri": (ikon_kamera, "#ff8a8a"),
    "Dizi replikleri": (ikon_tv, "#7fd4ff"),
    "Edebiyat": (ikon_kitap, "#c9a0ff"),
    "Şiir": (ikon_tuy, "#ff9ecf"),
    "Felsefe": (ikon_tapinak, "#9fb4ff"),
    "Kişisel gelişim": (ikon_buyume, "#4cd7a0"),
    "Mitoloji": (ikon_simsek, "#ffd24d"),
    "Oyun replikleri": (ikon_kumanda, "#7ef0c9"),
    "Şarkı sözleri": (ikon_nota, "#ff9f6b"),
    "Bilim & Tarih": (ikon_kumsaati, "#8fd3c8"),
    "Ünlü Sözler": (ikon_yildiz, "#f5e27a"),
    "Karışık": (ikon_zar, "#ffffff"),
}
VARSAYILAN_IKON = (ikon_yildiz, "#9fb4ff")   # kendi eklediğin yeni kategoriler için


class KategoriKarti(tk.Frame):
    """Solda simgesi, sağda adı olan tıklanabilir kategori kutusu."""

    def __init__(self, ana, ad, komut, bg=PANEL2, hover=HOVER, genislik=232, yukseklik=84):
        super().__init__(ana, bg=bg, width=genislik, height=yukseklik, cursor="hand2")
        self.pack_propagate(False)
        self.normal = bg
        self.hover = hover
        self.komut = komut
        ikon, renk = KATEGORI_IKONLARI.get(ad, VARSAYILAN_IKON)
        self.tuval = tk.Canvas(self, width=44, height=44, bg=bg, highlightthickness=0)
        self.tuval.pack(side="left", padx=(18, 10))
        ikon(self.tuval, renk)
        self.etiket = tk.Label(self, text=ad, font=(FONT, 13, "bold"), bg=bg, fg=YAZI,
                               wraplength=135, justify="left", anchor="w")
        self.etiket.pack(side="left", fill="x", expand=True, padx=(0, 10))
        for parca in (self, self.tuval, self.etiket):
            parca.bind("<Enter>", lambda e: self._renk(self.hover))
            parca.bind("<Leave>", lambda e: self._renk(self.normal))
            parca.bind("<Button-1>", lambda e: self.komut())

    def _renk(self, bg):
        self.config(bg=bg)
        self.tuval.config(bg=bg)
        self.etiket.config(bg=bg)


# ----------------------------------------------------------------------
# YARDIMCI FONKSİYON
# ----------------------------------------------------------------------

def satirlara_bol(metin, kutu_w, limit):
    """
    Sözü kelimeleri bölmeden satırlara ayırır.
    kutu_w: bir harf kutusunun genişliği, limit: bir satırın piksel sınırı.
    """
    satirlar, mevcut, px = [], [], 0
    bosluk = kutu_w // 2
    for kelime in metin.split():
        kelime_px = sum((kutu_w + 2) if c in oyun.ALFABE else (kutu_w // 2 + 2)
                        for c in kelime)
        ek = (bosluk if mevcut else 0) + kelime_px
        if mevcut and px + ek > limit:
            satirlar.append(mevcut)
            mevcut, px = [kelime], kelime_px
        else:
            mevcut.append(kelime)
            px += ek
    if mevcut:
        satirlar.append(mevcut)
    return satirlar


# ----------------------------------------------------------------------
# UYGULAMA
# ----------------------------------------------------------------------

class KriptogramArayuz:
    def __init__(self, kok):
        self.kok = kok
        kok.title("Kriptogram")
        try:
            self.simge = tk.PhotoImage(data=SIMGE_PNG)   # referans tutulmazsa simge kaybolur
            kok.iconphoto(True, self.simge)
        except tk.TclError:
            pass   # simge yüklenemezse oyun yine de çalışır
        yukseklik = min(780, kok.winfo_screenheight() - 80)
        kok.geometry(f"1040x{yukseklik}")
        kok.minsize(900, 600)
        kok.configure(bg=ARKA)

        self.icerik = tk.Frame(kok, bg=ARKA)
        self.icerik.pack(fill="both", expand=True)

        # Oyun durumu
        self.durum = None
        self.hucreler = []          # her harf kutusunun bileşenleri
        self.pad = {}               # ekran klavyesi: harf -> düğme
        self.sirali_harfler = []    # şifreli harfler, metindeki ilk görünme sırasıyla
        self.secili = None          # seçili şifreli harf
        self.bitti = False
        self.modal = False          # kazanma penceresi açıkken klavye kapalı
        self.zamanlayici = None
        self.ekran = "menu"
        self.oyuncu = "Anonim"      # skorların kaydedileceği isim
        self.sonuc = None           # biten oyunun sonucu (sonuç ekranını tekrar açmak için)

        kok.bind("<Key>", self.tus_basildi)
        self.oyuncu_ekrani(ilk=True)

    # ------------------------------------------------------------------
    # Ortak yardımcılar
    # ------------------------------------------------------------------

    def temizle(self):
        """Mevcut ekranı siler (zamanlayıcıyı da durdurur)."""
        if self.zamanlayici is not None:
            self.kok.after_cancel(self.zamanlayici)
            self.zamanlayici = None
        for parca in self.icerik.winfo_children():
            parca.destroy()
        self.hucreler = []
        self.pad = {}

    def ust_cubuk(self, baslik, geri_komut):
        """Menü dışı ekranların ortak üst çubuğu: Geri düğmesi + başlık."""
        cubuk = tk.Frame(self.icerik, bg=PANEL)
        cubuk.pack(fill="x")
        Dugme(cubuk, "← Geri", geri_komut, bg=PANEL, pady=8).pack(side="left", padx=8, pady=6)
        tk.Label(cubuk, text=baslik, font=(FONT, 15, "bold"), bg=PANEL, fg=YAZI
                 ).pack(side="left", padx=12)

    # ------------------------------------------------------------------
    # Oyuncu adı
    # ------------------------------------------------------------------

    def oyuncu_ekrani(self, ilk=False):
        """Oyuncu adını sorar. Boş bırakılırsa 'Anonim' olarak devam edilir."""
        self.temizle()
        self.ekran = "oyuncu"
        kutu = tk.Frame(self.icerik, bg=ARKA)
        kutu.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(kutu, text="Oyuncu adı", font=(FONT, 28, "bold"), bg=ARKA, fg=YAZI).pack()
        tk.Label(kutu, text="Skorların bu adla kaydedilecek.\n"
                            "Boş bırakırsan Anonim olarak devam edersin.",
                 font=(FONT, 12), bg=ARKA, fg=SOLUK, justify="center").pack(pady=(6, 24))

        giris = tk.Entry(kutu, font=(FONT, 18), justify="center", bg=HUCRE, fg=YAZI,
                         insertbackground=YAZI, relief="flat", width=18)
        giris.pack(ipady=8)
        if self.oyuncu != "Anonim":
            giris.insert(0, self.oyuncu)

        def devam(olay=None):
            self.oyuncu = giris.get().strip()[:15] or "Anonim"
            self.ana_menu()

        giris.bind("<Return>", devam)
        Dugme(kutu, "Devam", devam, bg=VURGU, hover=VURGU, font=(FONT, 14, "bold"),
              pady=12, genislik=22).pack(pady=(22, 6))
        if not ilk:
            Dugme(kutu, "← Vazgeç", self.ana_menu, genislik=22).pack(pady=6)
        giris.focus_set()

    # ------------------------------------------------------------------
    # Ana menü
    # ------------------------------------------------------------------

    def ana_menu(self):
        self.temizle()
        self.ekran = "menu"
        kutu = tk.Frame(self.icerik, bg=ARKA)
        kutu.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(kutu, text="K R İ P T O G R A M", font=(FONT, 36, "bold"),
                 bg=ARKA, fg=YAZI).pack()
        tk.Label(kutu, text="Şifreli sözün sırrını çöz", font=(FONT, 13),
                 bg=ARKA, fg=SOLUK).pack(pady=(4, 6))
        tk.Label(kutu, text=f"Oyuncu: {self.oyuncu}", font=(FONT, 13, "bold"),
                 bg=ARKA, fg=ALTIN).pack(pady=(0, 24))

        secenekler = [
            ("Yeni Oyun", self.kategori_ekrani, VURGU),
            ("Skor Tablosu", self.skor_ekrani, PANEL2),
            ("Nasıl Oynanır?", self.nasil_ekrani, PANEL2),
            ("Oyuncuyu Değiştir", self.oyuncu_ekrani, PANEL2),
            ("Çıkış", self.kok.destroy, PANEL2),
        ]
        for metin, komut, renk in secenekler:
            Dugme(kutu, metin, komut, bg=renk, font=(FONT, 16, "bold"),
                  pady=16, genislik=26).pack(pady=7)

    # ------------------------------------------------------------------
    # Kategori ve zorluk seçimi
    # ------------------------------------------------------------------

    def kategori_ekrani(self):
        self.temizle()
        self.ekran = "kategori"
        self.ust_cubuk("Kategori seç", self.ana_menu)

        izgara = tk.Frame(self.icerik, bg=ARKA)
        izgara.place(relx=0.5, rely=0.5, anchor="center")

        kategoriler = list(oyun.SOZLER.keys())
        for i, ad in enumerate(kategoriler):
            KategoriKarti(izgara, ad, lambda a=ad: self.zorluk_ekrani(a)
                          ).grid(row=i // 4, column=i % 4, padx=8, pady=8)

        i = len(kategoriler)
        KategoriKarti(izgara, "Karışık", lambda: self.zorluk_ekrani(random.choice(kategoriler)),
                      bg=VURGU, hover="#8aa3ff"
                      ).grid(row=i // 4, column=i % 4, padx=8, pady=8)

    def zorluk_ekrani(self, kategori):
        self.temizle()
        self.ekran = "zorluk"
        self.ust_cubuk(f"{kategori} - zorluk seç", self.kategori_ekrani)

        kartlar = tk.Frame(self.icerik, bg=ARKA)
        kartlar.place(relx=0.5, rely=0.5, anchor="center")

        for anahtar, ayar in oyun.ZORLUKLAR.items():
            kart = tk.Frame(kartlar, bg=PANEL, padx=34, pady=28)
            kart.pack(side="left", padx=14)
            renk = ZORLUK_RENKLERI.get(ayar["ad"], VURGU)
            tk.Label(kart, text=ayar["ad"], font=(FONT, 26, "bold"), bg=PANEL, fg=renk
                     ).pack(pady=(0, 12))
            ozet = (f"{ayar['acik_harf']} açık harf\n"
                    f"{ayar['ipucu']} ipucu hakkı\n"
                    f"Puan x{ayar['carpan']}")
            tk.Label(kart, text=ozet, font=(FONT, 14), bg=PANEL, fg=SOLUK, justify="center"
                     ).pack(pady=(0, 20))
            Dugme(kart, "Başla", lambda k=anahtar, c=kategori: self.oyun_baslat(c, k),
                  bg=renk, fg=ARKA, hover=renk, genislik=14, pady=12,
                  font=(FONT, 13, "bold")).pack()

    # ------------------------------------------------------------------
    # Oyun ekranı
    # ------------------------------------------------------------------

    def oyun_baslat(self, kategori, zorluk_anahtari):
        self.durum = oyun.oyun_hazirla(kategori, zorluk_anahtari)
        self.bitti = False
        self.secili = None
        self.sonuc = None
        self.oyun_ekrani()

    def oyun_ekrani(self):
        self.temizle()
        self.ekran = "oyun"
        d = self.durum

        # Üst çubuk: menü düğmesi, kategori/zorluk, sayaçlar, süre
        ust = tk.Frame(self.icerik, bg=PANEL)
        ust.pack(fill="x")
        Dugme(ust, "← Menü", self.menuye_don, bg=PANEL, pady=8).pack(side="left", padx=8, pady=6)
        tk.Label(ust, text=f"{d['kategori']}  ·  {d['zorluk']}", font=(FONT, 13, "bold"),
                 bg=PANEL, fg=YAZI).pack(side="left", padx=12)
        tk.Label(ust, text=self.oyuncu, font=(FONT, 12), bg=PANEL, fg=ALTIN
                 ).pack(side="left", padx=4)
        self.sure_var = tk.StringVar(value="Süre 00:00")
        tk.Label(ust, textvariable=self.sure_var, font=(FONT, 15, "bold"),
                 bg=PANEL, fg=VURGU).pack(side="right", padx=16)
        self.sayac_var = tk.StringVar()
        tk.Label(ust, textvariable=self.sayac_var, font=(FONT, 12),
                 bg=PANEL, fg=SOLUK).pack(side="right", padx=16)

        # Alt bölümler önce yerleştirilir ki bulmaca kalan alanı alsın
        self.aksiyon = tk.Frame(self.icerik, bg=ARKA)
        self.aksiyon.pack(side="bottom", pady=(2, 12))
        self.aksiyon_dugmeleri()

        klavye = tk.Frame(self.icerik, bg=ARKA)
        klavye.pack(side="bottom", pady=4)
        satir_bolumleri = [oyun.ALFABE[:15], oyun.ALFABE[15:]]
        for harfler in satir_bolumleri:
            satir = tk.Frame(klavye, bg=ARKA)
            satir.pack(pady=2)
            for harf in harfler:
                dugme = Dugme(satir, harf, lambda h=harf: self.harf_yaz(h),
                              font=(FONT, 11, "bold"), padx=8, pady=4, genislik=2)
                dugme.pack(side="left", padx=2)
                self.pad[harf] = dugme

        self.mesaj = tk.Label(self.icerik, text="", font=(FONT, 12), bg=ARKA, fg=SOLUK)
        self.mesaj.pack(side="bottom", pady=(4, 2))

        self.alan = tk.Frame(self.icerik, bg=ARKA)
        self.alan.pack(fill="both", expand=True)
        self.kok.update_idletasks()
        self.bulmaca_ciz()

        self.mesaj_goster("Bir harf kutusuna tıkla, sonra klavyeden harfi yaz.")
        if self.sirali_harfler:
            self.secili = next((h for h in self.sirali_harfler if h not in d["tahmin"]),
                               self.sirali_harfler[0])
        self.yenile()
        self.tik()

    def aksiyon_dugmeleri(self):
        """Oyun sırasındaki düğmeler: İpucu, Kontrol, Frekans, Pes."""
        for parca in self.aksiyon.winfo_children():
            parca.destroy()
        for metin, komut in [("İpucu", self.ipucu), ("Kontrol Et", self.kontrol),
                             ("Sıfırla", self.sifirla),
                             ("Harf Frekansı", self.frekans), ("Pes Et", self.pes)]:
            Dugme(self.aksiyon, metin, komut).pack(side="left", padx=6)

    def bitis_dugmeleri(self):
        """Oyun bitince Sonucu Göster / Yeni Oyun / Skor Tablosu / Ana Menü düğmelerini gösterir."""
        for parca in self.aksiyon.winfo_children():
            parca.destroy()
        Dugme(self.aksiyon, "Sonucu Göster", self.sonucu_goster, bg=VURGU, hover=VURGU
              ).pack(side="left", padx=6)
        Dugme(self.aksiyon, "Yeni Oyun", self.kategori_ekrani).pack(side="left", padx=6)
        Dugme(self.aksiyon, "Skor Tablosu", self.skor_ekrani).pack(side="left", padx=6)
        Dugme(self.aksiyon, "Ana Menü", self.ana_menu).pack(side="left", padx=6)

    def bulmaca_ciz(self):
        """Şifreli metni harf kutuları halinde çizer; sığması için kutu boyutunu seçer."""
        d = self.durum
        metin = d["sifreli"]

        genislik = self.alan.winfo_width()
        yukseklik = self.alan.winfo_height()
        limit = (genislik if genislik > 300 else 980) - 80
        uygun_yukseklik = (yukseklik if yukseklik > 150 else 400) - 20

        # Sığan en büyük kutu boyutunu seç
        for boyut in KUTU_BOYUTLARI:
            satirlar = satirlara_bol(metin, boyut[0], limit)
            if len(satirlar) * (boyut[1] + 10) <= uygun_yukseklik:
                break
        w, h, kucuk, buyuk = boyut

        kutu = tk.Frame(self.alan, bg=ARKA)
        kutu.place(relx=0.5, rely=0.5, anchor="center")

        self.hucreler = []
        self.sirali_harfler = []
        for satir in satirlar:
            satir_cerceve = tk.Frame(kutu, bg=ARKA)
            satir_cerceve.pack(pady=5)
            for sira, kelime in enumerate(satir):
                kelime_cerceve = tk.Frame(satir_cerceve, bg=ARKA)
                kelime_cerceve.pack(side="left", padx=(0 if sira == 0 else w // 2, 0))
                for c in kelime:
                    if c not in oyun.ALFABE:  # noktalama işareti
                        tk.Label(kelime_cerceve, text=c, font=(FONT, buyuk, "bold"),
                                 bg=ARKA, fg=SOLUK).pack(side="left", anchor="s", padx=1)
                        continue
                    cerceve = tk.Frame(kelime_cerceve, width=w, height=h, bg=HUCRE)
                    cerceve.pack(side="left", padx=1)
                    cerceve.pack_propagate(False)
                    ust = tk.Label(cerceve, text=c, font=(FONT, kucuk), bg=HUCRE, fg=SOLUK)
                    ust.pack(pady=(4, 0))
                    alt = tk.Label(cerceve, text="", font=(FONT, buyuk, "bold"),
                                   bg=HUCRE, fg=YAZI)
                    alt.pack(expand=True)
                    for parca in (cerceve, ust, alt):
                        parca.bind("<Button-1>", lambda e, harf=c: self.sec(harf))
                    self.hucreler.append({"c": c, "f": cerceve, "ust": ust, "alt": alt})
                    if c not in self.sirali_harfler:
                        self.sirali_harfler.append(c)

    def yenile(self):
        """Ekrandaki her şeyi mevcut oyun durumuna göre günceller."""
        d = self.durum
        for h in self.hucreler:
            c = h["c"]
            tahmin = d["tahmin"].get(c)
            zemin = SECILI if c == self.secili else HUCRE
            if tahmin:
                yazi = tahmin
                renk = ALTIN if c in d["kilitli"] else IYI
            else:
                yazi, renk = "_", SOLUK
            h["f"].config(bg=zemin)
            h["ust"].config(bg=zemin, fg=YAZI if c == self.secili else SOLUK)
            h["alt"].config(text=yazi, fg=renk, bg=zemin)

        kullanilan = set(d["tahmin"].values())
        for harf, dugme in self.pad.items():
            if harf in kullanilan:
                dugme.renk(ARKA, SOLUK)
            else:
                dugme.renk(PANEL2, YAZI)

        self.sayac_var.set(f"İpucu: {d['ipucu_hakki']}     Hata: {d['hata']}")

    def mesaj_goster(self, metin, renk=SOLUK, boyut=12, kalin=False):
        self.mesaj.config(text=metin, fg=renk, font=(FONT, boyut, "bold" if kalin else "normal"))

    def tik(self):
        """Süre sayacını yarım saniyede bir günceller."""
        if self.ekran != "oyun" or self.bitti:
            return
        gecen = time.time() - self.durum["baslangic"]
        self.sure_var.set("Süre " + oyun.sure_yaz(gecen))
        self.zamanlayici = self.kok.after(500, self.tik)

    # ------------------------------------------------------------------
    # Seçim ve harf atama
    # ------------------------------------------------------------------

    def sec(self, harf):
        if self.bitti:
            return
        self.secili = harf
        self.yenile()

    def kaydir(self, adim):
        """Sol/sağ ok tuşlarıyla bir sonraki/önceki şifreli harfe geçer."""
        if self.bitti or not self.sirali_harfler:
            return
        n = len(self.sirali_harfler)
        if self.secili in self.sirali_harfler:
            sira = (self.sirali_harfler.index(self.secili) + adim) % n
        else:
            sira = 0
        self.secili = self.sirali_harfler[sira]
        self.yenile()

    def sonraki_bos(self):
        """Atama yapıldıktan sonra seçimi sıradaki boş harfe taşır."""
        if not self.sirali_harfler or self.secili not in self.sirali_harfler:
            return
        n = len(self.sirali_harfler)
        baslangic = self.sirali_harfler.index(self.secili)
        for adim in range(1, n + 1):
            aday = self.sirali_harfler[(baslangic + adim) % n]
            if aday not in self.durum["tahmin"]:
                self.secili = aday
                return

    def harf_yaz(self, duz):
        """Seçili şifreli harfe 'duz' harfini atar."""
        if self.bitti or self.ekran != "oyun":
            return
        d = self.durum
        c = self.secili
        if c is None:
            self.mesaj_goster("Önce bir harf kutusuna tıkla.", UYARI)
            return
        if c in d["kilitli"]:
            self.mesaj_goster(f"{c} harfi açık (ipucu), değiştirilemez.", UYARI)
            return
        for baska, atanan in d["tahmin"].items():
            if atanan == duz and baska != c:
                self.mesaj_goster(f"{duz} zaten {baska} harfine atanmış. "
                                  f"Önce {baska} harfini sil (Backspace).", UYARI)
                return

        with redirect_stdout(io.StringIO()):
            oyun.harf_ata(d, c, duz)
        self.mesaj_goster(f"{c} = {duz}", SOLUK)
        self.sonraki_bos()
        self.yenile()
        self.kazanma_kontrol()

    def sil(self):
        d = self.durum
        c = self.secili
        if self.bitti or c is None:
            return
        if c in d["kilitli"]:
            self.mesaj_goster("Bu harf açık (ipucu), silinemez.", UYARI)
        elif c not in d["tahmin"]:
            self.mesaj_goster("Bu harfe henüz atama yapılmamış.", SOLUK)
        else:
            with redirect_stdout(io.StringIO()):
                oyun.harf_sil(d, c)
            self.mesaj_goster(f"{c} harfinin ataması silindi.", SOLUK)
        self.yenile()

    def tus_basildi(self, olay):
        if self.ekran != "oyun" or self.bitti or self.modal:
            return
        if olay.keysym in ("BackSpace", "Delete"):
            self.sil()
        elif olay.keysym == "Right":
            self.kaydir(1)
        elif olay.keysym == "Left":
            self.kaydir(-1)
        elif olay.char:
            harf = oyun.buyut(olay.char)
            if len(harf) == 1 and harf in oyun.ALFABE:
                self.harf_yaz(harf)

    # ------------------------------------------------------------------
    # Düğme işlemleri
    # ------------------------------------------------------------------

    def ipucu(self):
        if self.bitti:
            return
        tampon = io.StringIO()
        with redirect_stdout(tampon):
            oyun.ipucu_ver(self.durum)
        mesaj = tampon.getvalue().strip()
        self.mesaj_goster(mesaj, UYARI if "kalmadı" in mesaj else ALTIN)
        self.yenile()
        self.kazanma_kontrol()

    def kontrol(self):
        if self.bitti:
            return
        tampon = io.StringIO()
        with redirect_stdout(tampon):
            oyun.kontrol_et(self.durum)
        mesaj = tampon.getvalue().strip()
        self.mesaj_goster(mesaj, KOTU if "bulundu" in mesaj else IYI)
        self.yenile()

    def sifirla(self):
        """Yaptığın tüm atamaları siler. Açık harfler ve ipucuyla açılanlar kalır; ceza yoktur."""
        if self.bitti:
            return
        d = self.durum
        silinecek = [k for k in d["tahmin"] if k not in d["kilitli"]]
        if not silinecek:
            self.mesaj_goster("Sıfırlanacak bir atama yok.", SOLUK)
            return
        if not messagebox.askyesno("Sıfırla",
                                   "Yaptığın tüm atamalar silinsin mi?\n"
                                   "(Açık harfler ve ipucuyla açılanlar kalır.)"):
            return
        for k in silinecek:
            del d["tahmin"][k]
        self.secili = next((h for h in self.sirali_harfler if h not in d["tahmin"]), None)
        self.mesaj_goster(f"{len(silinecek)} atama sıfırlandı.", SOLUK)
        self.yenile()

    def frekans(self):
        sayac = Counter(c for c in self.durum["sifreli"] if c in oyun.ALFABE)
        parcalar = [f"{h}:{n}" for h, n in sayac.most_common()]
        satirlar = ["    ".join(parcalar[i:i + 8]) for i in range(0, len(parcalar), 8)]
        messagebox.showinfo("Harf frekansları",
                            "Şifreli metindeki harfler (çoktan aza):\n\n" + "\n".join(satirlar))

    def pes(self):
        if self.bitti:
            return
        if not messagebox.askyesno("Pes et", "Pes edersen bu oyunun skoru kaydedilmez. Emin misin?"):
            return
        d = self.durum
        self.bitti = True
        if self.zamanlayici is not None:
            self.kok.after_cancel(self.zamanlayici)
            self.zamanlayici = None
        for harf in oyun.sifreli_harfler(d):
            d["tahmin"][harf] = d["cozum"][harf]
        self.secili = None
        self.yenile()
        self.sonuc = {"kazandi": False, "puan": None, "sure": time.time() - d["baslangic"]}
        if d["kaynak"]:
            self.mesaj_goster(f"Kaynak: {d['kaynak']}", ALTIN, 18, True)
        else:
            self.mesaj_goster("Pes ettin. Çözüm yukarıda görünüyor.", UYARI, 14, True)
        self.bitis_dugmeleri()
        self.sonuc_penceresi()

    def menuye_don(self):
        if not self.bitti:
            if not messagebox.askyesno("Menüye dön", "Oyundan çıkılsın mı? İlerlemen kaybolur."):
                return
        self.ana_menu()

    # ------------------------------------------------------------------
    # Kazanma
    # ------------------------------------------------------------------

    def kazanma_kontrol(self):
        if oyun.kazandi_mi(self.durum):
            self.kazandi()

    def kazandi(self):
        d = self.durum
        self.bitti = True
        if self.zamanlayici is not None:
            self.kok.after_cancel(self.zamanlayici)
            self.zamanlayici = None
        sure = time.time() - d["baslangic"]
        puan = oyun.puan_hesapla(d, sure)

        # Skor, oyun başında girilen oyuncu adıyla otomatik kaydedilir
        oyun.skor_kaydet(self.oyuncu, puan, d["kategori"], d["zorluk"], sure)

        self.secili = None
        self.yenile()
        self.sonuc = {"kazandi": True, "puan": puan, "sure": sure}
        if d["kaynak"]:
            self.mesaj_goster(f"Kaynak: {d['kaynak']}", ALTIN, 18, True)
        else:
            self.mesaj_goster("Tebrikler! Şifreyi çözdün.", IYI, 14, True)
        self.bitis_dugmeleri()
        self.sonuc_penceresi()

    def sonucu_goster(self):
        """'Sonucu Göster' düğmesi: kapatılan sonuç ekranını yeniden açar."""
        if self.sonuc and not self.modal:
            self.sonuc_penceresi()

    def sonuc_penceresi(self):
        """Çözümü, kaynağı ve (kazandıysan) puanı büyük bir pencerede gösterir."""
        d = self.durum
        s = self.sonuc
        self.modal = True
        pencere = tk.Toplevel(self.kok)
        pencere.title("Tebrikler!" if s["kazandi"] else "Çözüm")
        pencere.configure(bg=PANEL)
        pencere.resizable(False, False)
        pencere.transient(self.kok)
        pencere.minsize(720, 380)

        baslik, renk = ("TEBRİKLER!", IYI) if s["kazandi"] else ("ÇÖZÜM", UYARI)
        tk.Label(pencere, text=baslik, font=(FONT, 34, "bold"), bg=PANEL, fg=renk
                 ).pack(padx=50, pady=(28, 10))
        tk.Label(pencere, text=d["duz"], font=(FONT, 16), bg=PANEL, fg=YAZI,
                 wraplength=640, justify="center").pack(padx=40, pady=(0, 10))
        if d["kaynak"]:
            # Kaynak, söz metninden daha büyük ve dikkat çekici
            tk.Label(pencere, text=f"— {d['kaynak']}", font=(FONT, 22, "bold"),
                     bg=PANEL, fg=ALTIN, wraplength=640, justify="center"
                     ).pack(padx=40, pady=(0, 14))

        if s["kazandi"]:
            istatistik = (f"Süre: {oyun.sure_yaz(s['sure'])}     Hata: {d['hata']}     "
                          f"İpucu: {d['ipucu_kullanilan']}     Kontrol: {d['kontrol_sayisi']}")
            tk.Label(pencere, text=istatistik, font=(FONT, 13), bg=PANEL, fg=SOLUK
                     ).pack(pady=(6, 0))
            tk.Label(pencere, text=f"PUAN: {s['puan']}", font=(FONT, 34, "bold"),
                     bg=PANEL, fg=ALTIN).pack(pady=(6, 4))
            tk.Label(pencere, text=f"Skorun \"{self.oyuncu}\" adıyla kaydedildi.",
                     font=(FONT, 12), bg=PANEL, fg=SOLUK).pack(pady=(0, 18))
        else:
            tk.Label(pencere, text="Pes ettiğin için bu oyunun skoru kaydedilmedi.",
                     font=(FONT, 12), bg=PANEL, fg=SOLUK).pack(pady=(8, 18))

        def kapat():
            self.modal = False
            pencere.destroy()

        def skora_git():
            kapat()
            self.skor_ekrani()

        dugmeler = tk.Frame(pencere, bg=PANEL)
        dugmeler.pack(pady=(0, 28))
        if s["kazandi"]:
            Dugme(dugmeler, "Skor Tablosu", skora_git, font=(FONT, 13, "bold"),
                  padx=26, pady=11).pack(side="left", padx=8)
        Dugme(dugmeler, "Tamam", kapat, bg=VURGU, hover=VURGU, font=(FONT, 13, "bold"),
              padx=34, pady=11).pack(side="left", padx=8)

        pencere.protocol("WM_DELETE_WINDOW", kapat)
        pencere.update_idletasks()
        x = self.kok.winfo_rootx() + (self.kok.winfo_width() - pencere.winfo_width()) // 2
        y = self.kok.winfo_rooty() + (self.kok.winfo_height() - pencere.winfo_height()) // 3
        pencere.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        try:
            pencere.wait_visibility()   # bazı sistemlerde pencere görünmeden grab_set hata verir
            pencere.grab_set()
        except tk.TclError:
            pass

    # ------------------------------------------------------------------
    # Skor tablosu ve yardım ekranları
    # ------------------------------------------------------------------

    def skor_ekrani(self, filtre="Tümü"):
        self.temizle()
        self.ekran = "skor"
        self.ust_cubuk("Skor tablosu", self.ana_menu)

        # Zorluk filtresi
        filtre_cubugu = tk.Frame(self.icerik, bg=ARKA)
        filtre_cubugu.pack(pady=(18, 8))
        for ad in ["Tümü", "Kolay", "Orta", "Zor"]:
            secili = (ad == filtre)
            Dugme(filtre_cubugu, ad, lambda a=ad: self.skor_ekrani(a),
                  bg=VURGU if secili else PANEL2, hover=VURGU if secili else HOVER,
                  padx=16, pady=6).pack(side="left", padx=4)

        skorlar = oyun.skorlari_yukle()
        if filtre != "Tümü":
            skorlar = [s for s in skorlar if s.get("zorluk") == filtre]
        skorlar.sort(key=lambda s: s.get("puan", 0), reverse=True)

        tablo = tk.Frame(self.icerik, bg=ARKA)
        tablo.pack(pady=10)

        if not skorlar:
            tk.Label(tablo, text="Henüz kayıtlı skor yok. İlk rekoru sen kır!",
                     font=(FONT, 14), bg=ARKA, fg=SOLUK).pack(pady=40)
            return

        sutunlar = [("Sıra", 5), ("İsim", 16), ("Puan", 8), ("Kategori", 18),
                    ("Zorluk", 9), ("Süre", 8), ("Tarih", 12)]
        for j, (baslik, genislik) in enumerate(sutunlar):
            tk.Label(tablo, text=baslik, font=(FONT, 11, "bold"), width=genislik,
                     anchor="w", bg=PANEL, fg=VURGU, padx=6, pady=6
                     ).grid(row=0, column=j, sticky="we")

        madalya = {1: ALTIN, 2: "#c0c6d6", 3: "#d99a6c"}
        for i, s in enumerate(skorlar[:10], start=1):
            zemin = PANEL2 if i % 2 else PANEL
            degerler = [str(i), s.get("isim", "?"), str(s.get("puan", 0)),
                        s.get("kategori", "-"), s.get("zorluk", "-"),
                        oyun.sure_yaz(s.get("sure", 0)), s.get("tarih", "")]
            for j, (deger, (_, genislik)) in enumerate(zip(degerler, sutunlar)):
                renk = madalya.get(i, YAZI) if j in (0, 2) else YAZI
                tk.Label(tablo, text=deger, font=(FONT, 11, "bold" if j in (0, 2) else "normal"),
                         width=genislik, anchor="w", bg=zemin, fg=renk, padx=6, pady=5
                         ).grid(row=i, column=j, sticky="we")

    def nasil_ekrani(self):
        self.temizle()
        self.ekran = "nasil"
        self.ust_cubuk("Nasıl oynanır?", self.ana_menu)

        kutu = tk.Frame(self.icerik, bg=ARKA)
        kutu.place(relx=0.5, rely=0.5, anchor="center")

        metin = (
            "Amaç\n"
            "Bir sözün her harfi başka bir harfle değiştirilmiştir. Hangi şifreli harfin\n"
            "hangi gerçek harfe karşılık geldiğini bulup sözü çöz. Aynı harf her zaman\n"
            "aynı harfe dönüşür ve hiçbir harf kendine dönüşmez.\n\n"
            "Kontroller\n"
            "•  Bir harf kutusuna tıkla: aynı şifreli harfin tüm kutuları seçilir\n"
            "•  Klavyeden harfi yaz veya ekrandaki harf tuşlarına tıkla\n"
            "•  Backspace / Delete: seçili harfin atamasını sil\n"
            "•  Sol / Sağ ok: önceki / sonraki şifreli harfe geç\n"
            "•  İpucu: bir harfi açar (hak sınırlı)    Kontrol Et: yanlışları bulup siler\n"
            "•  Sıfırla: yaptığın tüm atamaları siler (açık/ipucu harfleri kalır, ceza yok)\n"
            "•  Harf Frekansı: hangi şifreli harf kaç kez geçiyor\n\n"
            "Puanlama\n"
            "Puan = (1000 - süre(sn) - 25 x hata - 100 x ipucu - 50 x kontrol) x çarpan\n"
            "Çarpan: Kolay x1, Orta x2, Zor x3\n\n"
            "Taktik\n"
            "Türkçede en sık geçen harfler genelde A, E, İ, R, L, N'dir. Kısa kelimelere\n"
            "(BİR, DE, VE, Mİ) dikkat et ve harf frekansından yararlan."
        )
        tk.Label(kutu, text=metin, font=(FONT, 12), bg=ARKA, fg=YAZI,
                 justify="left").pack()


# ----------------------------------------------------------------------
# BAŞLATMA
# ----------------------------------------------------------------------

def main():
    # Windows'ta yüksek çözünürlüklü ekranlarda yazıların net görünmesi için
    if sys.platform == "win32":
        try:
            import ctypes
            # Görev çubuğunda Python'un simgesi yerine oyunun kendi simgesi görünsün
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("kriptogram.oyunu")
        except Exception:
            pass
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

    kok = tk.Tk()
    KriptogramArayuz(kok)
    kok.mainloop()


if __name__ == "__main__":
    main()
