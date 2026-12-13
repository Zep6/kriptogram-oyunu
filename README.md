# Kriptogram Oyunu

Python ile geliştirdiğim, **Programlamaya Giriş** dersi dönem projesi olan bir kriptogram (şifre çözme) oyunu.

- **Hazırlayan:** Zeynep KARA

## Oyun Nedir?

Kriptogramda bir sözün her harfi başka bir harfle değiştirilir (örneğin A yerine K, B yerine M). Oyuncu, şifreli metne bakıp hangi harfin hangisine karşılık geldiğini tahmin ederek sözü çözmeye çalışır. Bu oyunda aynı harf her zaman aynı harfe dönüşür ve hiçbir harf kendisine dönüşmez.

## Özellikler

- **İki sürüm:** Pencereli arayüz (Tkinter) ve terminal sürümü
- **11 kategori:** Atasözleri, Film replikleri, Dizi replikleri, Edebiyat, Şiir, Felsefe, Kişisel gelişim, Mitoloji, Oyun replikleri, Şarkı sözleri, Bilim & Tarih (ve rastgele seçen "Karışık" mod)
- **3 zorluk seviyesi:** Kolay, Orta, Zor (açık harf sayısı, ipucu hakkı ve puan çarpanı değişir)
- **Yardımcı araçlar:** İpucu, Kontrol Et (yanlışları bulup siler), Harf Frekansı, Sıfırla (tüm atamaları siler), harf silme
- **Skor tablosu:** `skorlar.json` dosyasında kalıcı, zorluğa göre filtrelenebilir
- **Oyuncu adı:** Oyun açılırken bir kez sorulur, skorlar bu adla otomatik kaydedilir (ana menüden değiştirilebilir)
- **Kategori simgeleri:** Her kategorinin kendine ait simgesi vardır (film için kamera, edebiyat için kitap vb.)
- **Sonuç ekranı:** Çözüm, kaynak ve puan büyük bir pencerede gösterilir; pencere kapatılsa bile "Sonucu Göster" düğmesiyle yeniden açılır
- **Türkçe desteği:** `i/İ`, `ı/I` büyük-küçük harf dönüşümü ve 29 harflik Türk alfabesi doğru işlenir
- Sözlerin kaynakları (film adı, yazar vb.) oyun bitince gösterilir

## Gereksinimler

- Python 3.8 veya üzeri (Anaconda ile de çalışır)
- Ek kütüphane gerekmez. Tkinter ve kullanılan diğer modüller Python ile birlikte gelir.

## Nasıl Çalıştırılır?

`main.py` ve `arayuz.py` dosyaları **aynı klasörde** olmalıdır.

**Arayüzlü sürüm (önerilen):**

```
python arayuz.py
```

**Terminal sürümü:**

```
python main.py
```

**Windows'ta tek tıkla:** `Oyunu_Baslat.bat` dosyasına çift tıklayarak da arayüzlü sürümü açabilirsiniz.

> ZIP olarak indirdiyseniz önce dosyaları bir klasöre **çıkarın** (sağ tık → Tümünü ayıkla / Dizine çıkart). Arşiv programının içinden doğrudan çalıştırırsanız `arayuz.py` bulunamaz.

> Not: Arayüzlü sürümü Jupyter Notebook içinde değil, terminalden (Anaconda Prompt, CMD vb.) veya Spyder / VS Code gibi bir editörden çalıştırın. Linux'ta Tkinter eksikse `sudo apt install python3-tk` ile kurulabilir.

## Nasıl Oynanır?

1. Oyun açılınca adını yaz (boş bırakırsan "Anonim" olarak devam edilir).
2. **Yeni Oyun**'dan bir kategori ve zorluk seç.
3. Bir harf kutusuna tıkla; aynı şifreli harfin tüm kutuları seçilir.
4. Klavyeden gerçek harfi yaz ya da ekrandaki harf tuşlarına tıkla.
5. Tüm harfleri doğru eşleştirirsen oyunu kazanırsın ve skorun kaydedilir.

| Kontrol | İşlev |
|---|---|
| Backspace / Delete | Seçili harfin atamasını siler |
| Sol / Sağ ok | Önceki / sonraki şifreli harfe geçer |
| İpucu | Bir harfi açar (hak sınırlı) |
| Kontrol Et | Yanlış atamaları bulup siler (puan düşer) |
| Sıfırla | Yaptığın tüm atamaları siler (ceza yok) |
| Harf Frekansı | Hangi şifreli harfin kaç kez geçtiğini gösterir |
| Pes Et | Çözümü gösterir (skor kaydedilmez) |

Terminal sürümünde komutlar: `K=A` (harf ata), `sil K`, `ipucu`, `kontrol`, `frekans`, `yardim`, `pes`.

## Puanlama

```
Puan = (1000 - süre(sn) - 25 x hata - 100 x ipucu - 50 x kontrol) x zorluk çarpanı
```

Çarpanlar: Kolay x1, Orta x2, Zor x3. Çarpan öncesi puan en az 100'dür.

| Zorluk | Açık harf | İpucu hakkı | Çarpan |
|---|---|---|---|
| Kolay | 3 | 5 | x1 |
| Orta | 1 | 3 | x2 |
| Zor | 0 | 1 | x3 |

## Proje Yapısı

```
main.py        # Oyun mantığı (şifre üretme, puan, skor, söz havuzu) + terminal sürümü
arayuz.py      # Tkinter arayüzü; oyun mantığı için main.py'yi kullanır
Oyunu_Baslat.bat  # Windows'ta oyunu tek tıkla açar
skorlar.json   # Oyun oynandıkça otomatik oluşur
README.md
```

## Geliştirme Sürecinde Yapay Zeka Kullanımı

Projeyi geliştirirken yapay zeka aracı olarak **Claude (Anthropic)** kullandım. Bir diğer yapay zeka aracı olan Gemini ile gerekli düzenlemeleri yaparken kategoriler için sözler araştırırken destek aldım. Oyunumda bulunan birkaç kategori başlığı yapay zeka araçları için telif sorunu çıkarttığından sorunumu telif konusunda engellemeleri olmayan Deepseek yapay zeka aracı ile birlikte çözdük. Süreci yapay zeka ile birlikte şu aşamalarda yürüttüm:

| Aşama | Ne yaptım / yapay zeka ne yaptı |
|---|---|
| **Fikir** | Ödev için bir oyun yapmak istediğimi, konunun kriptogram olmasını söyledim. Claude oyunun nasıl çalışacağını, hangi özelliklerin eklenebileceğini (zorluk, ipucu, skor tablosu) önerdi ve proje yapısını planladı. |
| **Kodlama** | Claude ilk terminal sürümünü yazdı ve kodu bölüm bölüm açıkladı. Kategorileri, zorluk seçimini, Sıfırla düğmesini, Karışık seçeneğini ve oyuncu adı özelliğini ben istedim; Claude bunları koda ekledi. |
| **Hata ayıklama** | Kodumu ve söz havuzumu Claude'a yapıştırarak kontrol ettirdim. Aşağıdaki sorunlar bu şekilde bulundu. |
| **İyileştirme** | Oyunu ilk başta Jupyter Notebook kullanarak hazırladık, sonrasında oyunu pencereli olarak güncelledik. Terminal sürümünü bozmadan Tkinter arayüzünü ayrı bir dosya (`arayuz.py`) olarak ekledik. |

### Karşılaştığım sorunlar ve çözümleri

- **Türkçe büyük/küçük harf:** Python'un `upper()` fonksiyonu `i` harfini `I` yapıyordu (doğrusu `İ`). Bunun için `i→İ` ve `ı→I` dönüşümünü önce yapan bir `buyut()` fonksiyonu yazıldı.
- **Boş söz hatası:** Söz listesinde yanlışlıkla bırakılan boş kayıtlar oyunun tek hamlede "kazanıldı" demesine yol açabiliyordu. Bunu `sozleri_denetle()` fonksiyonuyla yakalıyoruz (terminal sürümü açılırken uyarı olarak yazdırılır).
- **Alfabede olmayan harfler ve yazım hataları:** `â` gibi Türk alfabesinde olmayan harfler şifrelenmediği için ekranda açık kalıyordu. Yazım hatalı kelimeler de (ör. "aileler" yerine "ailerler") oyuncuyu yanıltacaktı. Hepsi düzeltildi, denetim fonksiyonu bunları uyarı olarak gösteriyor.
- **Zorluk seviyelerini elle belirleme:** Yapay zekanın ilk önerisi zorluğu sözün uzunluğuna göre otomatik belirliyordu. Ben sözleri zorluklara kendim ayırmak istedim ve söz havuzunu kategori → zorluk → söz biçiminde iç içe bir sözlük olarak yeniden düzenledim.
- **Arayüz ve Jupyter:** Tkinter penceresi Jupyter Notebook içinde düzgün çalışmadığı için projeyi `.py` dosyası olarak çalıştırmaya geçtim.
- **Kaynak bilgisi:** Alıntıların kaynaklarındaki fazla boşluklar kodla temizlendi, yanlış görünen kaynaklar kontrol edildi.

### Örnek komutlarım (kısaca)

- "Python ile kriptogram oyunu yapmak istiyorum, bana yardımcı olur musun?"
- "Oyuna şu kategorileri de ekleyelim ve kategori seçmeli olsun."
- "Bak bakalım bir hata görüyor musun?" (kodu yapıştırarak)
- "Oyuna sıfırla düğmesi ve oyuncu adı özelliği eklemek istiyorum."

### Benim katkım

Oyunun konusunu ve özelliklerini ben belirledim. Film, dizi, edebiyat, şiir, oyun ve şarkı sözü kategorilerindeki sözleri kendim tek tek araştırıp ekledim. Oyun penceresinde oyunun oynanışını zorlaştıran bazı özellikleri kaldırdım, bazılarını revize ettim. Kodu çalıştırıp test ettim, hataları ve yazım yanlışlarını düzelttim. Yapay zekadan gelen kodu bölümlere ayırıp ne yaptığını anlayarak ilerledim.

## Notlar

- Oyundaki alıntılar ve sözler ilgili eser sahiplerine aittir. Bu proje yalnızca bir ders ödevi olup ticari bir amacı yoktur.
- Skor kayıtları bilgisayarında `skorlar.json` dosyasında tutulur.
