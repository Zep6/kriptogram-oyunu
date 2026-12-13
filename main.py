#!/usr/bin/env python
# coding: utf-8

# In[ ]:


"""
KRİPTOGRAM OYUNU
----------------
Her harfin başka bir harfle değiştirildiği şifreli bir sözü çözmeye çalışırsınız.

Özellikler:
- 10 farklı konu kategorisi ve 3 zorluk seviyesi (Kolay / Orta / Zor)
- İpucu, kontrol, harf silme ve harf frekansı komutları
- Süre, hata ve ipucuna göre puan hesabı
- skorlar.json dosyasında kalıcı skor tablosu

Çalıştırmak için:  python main.py
(Jupyter Notebook içinde de çalışır: kodu bir hücreye yapıştırıp çalıştırın.)
"""

import json
import os
import random
import re
import time
from collections import Counter
from datetime import datetime

# ----------------------------------------------------------------------
# AYARLAR
# ----------------------------------------------------------------------

# Türk alfabesi (29 harf)
ALFABE = "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"

# Ekranda bir satıra sığacak en fazla harf sayısı
SATIR_GENISLIGI = 18

# Zorluk seviyeleri:
#   ipucu     -> kullanılabilecek ipucu hakkı
#   acik_harf -> oyun başında bedava açılan harf sayısı
#   carpan    -> puan çarpanı
ZORLUKLAR = {
    "1": {"ad": "Kolay", "ipucu": 5, "acik_harf": 3, "carpan": 1},
    "2": {"ad": "Orta", "ipucu": 3, "acik_harf": 1, "carpan": 2},
    "3": {"ad": "Zor", "ipucu": 1, "acik_harf": 0, "carpan": 3},
}

# Kategori ve zorluk bazlı söz havuzu
SOZLER = {
    "Atasözleri": {
        "Kolay": [
            "Aç ayı oynamaz.",
            "Ağaç yaşken eğilir.",
            "Üzümü ye, bağını sorma.",
            "Damlaya damlaya göl olur.",
            "Ne ekersen onu biçersin.",
        ],
        "Orta": [
            "Sakla samanı, gelir zamanı.",
            "Bugünün işini yarına bırakma.",
            "Ayağını yorganına göre uzat.",
            "Üzüm üzüme baka baka kararır.",
            "Komşu komşunun külüne muhtaç.",
        ],
        "Zor": [
            "Bin bilsen de bir bilene danış.",
            "Bir elin nesi var, iki elin sesi var.",
            "Tatlı dil yılanı deliğinden çıkarır.",
            "Gözden ırak olan gönülden de ırak olur.",
            "Bir fincan kahvenin kırk yıl hatırı vardır.",
        ],
    },
    "Film replikleri": {
        "Kolay": [
            {"soz": "Güç seninle olsun.", "kaynak": "Star Wars,1977"},
            {"soz": "Sonsuzluk ve ötesine.", "kaynak": "Toy story,1995"},
            {"soz": "Neden bu kadar ciddisin?", "kaynak": "The Dark Knight,2008"},
            {"soz": "Benimle mi konuşuyorsun?", "kaynak": " Taxi driver,1976 "},
            {"soz": "Ev gibisi yok.", "kaynak": "The Wizard of Oz,1939"},
            {"soz": "Ben senin babanım.", "kaynak": "Star Wars,1977"},
        ],
        "Orta": [
            {"soz": "Ölü insanlar görüyorum.", "kaynak": "The Sixth Sense,1999"},
            {"soz": "Ona asla reddedemeyeceği bir teklifte bulunacağım.", "kaynak": "The Godfather,1972"},
             {"soz": "Sevgi , zaman ve mekanı aşan tek şeydir.", "kaynak": "Interstellar,2014"},
             {"soz": "Gülümse , çünkü bu insanların kafasını karıştırır.", "kaynak": "Joker,2019"},
             {"soz": "Bazen en doğru seçimler , bizden en çok şey götürenlerdir.", "kaynak": "Spider Man 2 , 2004"},
        ],
        "Zor": [
            {"soz": "Olur da görüşemezsek ; şimdiden iyi günler , iyi akşamlar , iyi geceler.", "kaynak": "The Truman Show , 1998"},
            {"soz": "Çünkü hayatımı kontrol edememe fikrinden hoşlanmıyorum.", "kaynak": " The Matrix , 1999"},
            {"soz": "Umut iyi bir şeydir , belki de en iyisi. Ve iyi şeyler asla ölmez.", "kaynak": "The Shawshank Redemption , 1994"},
            {"soz": "Ya kahraman olarak ölürsün ya da kendini kötü adama dönüşürken görecek kadar uzun yaşarsın.", "kaynak": "The Dark Knight , 2008 "},
            {"soz": "Bu maskenin altında etten fazlası var. Bu maskenin altında bir fikir var ve fikirlere kurşun işlemez.", "kaynak": "V for Vendetta , 2005"},
            {"soz": "Dün tarihtir , yarın bir gizemdir ama bugün bir armağandır. Bu yüzden ona şimdi denir. ", "kaynak": "Kung Fu Panda , 2008 "},
        ],
    },
    "Dizi replikleri": {
        "Kolay": [
            {"soz": "Hayır, sadece yarımız aptal; kalan yarımız ise sahtekar.", "kaynak": "Better call saul"},
            {"soz": "İnsan hak ettiğini değil, alabildiğini alır", "kaynak": "Peaky Blinders"},
            {"soz": "Cinayet ben oldum cinayet.", "kaynak": "Behzat Ç."},
            {"soz": "Her ihanet sevgiyle başlar.", "kaynak": "Ezel"},
            {"soz": "Seni anımsayan son kişi kadar uzun yaşarsın.", "kaynak": "Westworld"},
            {"soz": "Bir sanatçıya emeği için değil, vizyonu için ödeme yapılır.", "kaynak": "Prison Break"},
            {"soz": "Hayallerim yok. Hedeflerim var.", "kaynak": "Suits"},
         ],
        "Orta": [
             {"soz": "Filizlendikten sonra bir fikri asla öldüremezsiniz.", "kaynak": "Sherlock"},
             {"soz": "Seninle tanıştığımda, hayatımın geri kalanını geçireceğim kişiyle tanıştığımı sanmıştım.", "kaynak": "Grey's Anatomy"},
             {"soz": "Sınırlar diğer insanları dışarıda tutmaz. Seni içeriye hapseder.", "kaynak": "Grey's Anatomy"},
             {"soz": "İnsanların 'ama' kelimesinden önce söylediklerinin hiçbir önemi yoktur.", "kaynak": "Game Of Thrones"},
             {"soz": "Taht oyunu oynarken ya kazanırsın ya da ölürsün; ortası yoktur.", "kaynak": "Game Of Thrones"},
             {"soz": "Tehlikede olan ben değilim; tehlike benim. kapıyı çalan adam benim.", "kaynak": "Breaking Bad"},
             {"soz": "Ne kadar da inanarak boş konuşuyor, görüyor musunuz.", "kaynak": "Prens"},
             {"soz": "Kararsızlık yüzünden kaybedilen, yanlış karar yüzünden kaybedilenden daha fazladır.", "kaynak": "The Sopranos"},
             {"soz": "Senin 'aşk' dediğin şeyi, benim gibi adamlar naylon çorap satmak için icat etti.", "kaynak": "Mad Men"},
        ],
        "Zor": [
            {"soz": "Bir adama silah verirseniz bir bankayı soyabilir; ancak ona bir banka verirseniz dünyayı soyabilir. ", "kaynak": "Mr. Robot "},
            {"soz": "Başka bir insanla bağ kurabilmeyi çok kolay bir şeymiş gibi gösteriyorlar; sanki kimse onlara bunun dünyadaki en zor şey olduğunu söylememiş gibi.", "kaynak": "Dexter"},
            {"soz": "Özür dilemek ölmekten çok daha kötü bir ceza herkes ölür çok az insan yaptıkları kötü şeyler için gerçekten pişmanlık duyar", "kaynak": "Mentalist "},
            {"soz": "Biz ayrı ayrı cümleler içinde şiir gibiyiz de, bir araya gelince devrik bir cümleden ileri gidemiyoruz.", "kaynak": "Leyla ile Mecnun"},
            {"soz": "Bazen hayat karanlık bir tünel gibidir; tünelin ucundaki ışığı her zaman göremezsiniz ama ilerlemeye devam ederseniz daha iyi bir yere varırsınız.", "kaynak": "Avatar: The Last Airbender"},
            {"soz": "Uzun zamandır karanlıkta yaşıyorum. Yıllar geçtikçe gözlerim alıştı, ta ki karanlık benim dünyam olana ve görebilene kadar.", "kaynak": "Dexter"},
            {"soz": "Kadınlara göre erkekler güvenilmez, erkeklere göre kadınlar güvenilmez, biri de çıkıp demiyor ki cinsiyetle alakası yok şahsiyet meselesi.", "kaynak": "Şahsiyet"},
            {"soz": "Hayatınızdan çıkardığınız kişi size, 'Benim gibisini asla bulamazsın' derse. Ona şu cevabı verin; Amaç bu zaten!", "kaynak": "Şahsiyet"},
            {"soz": "Ekmek aslanın ağzında derler ya, aslanın da mide boş biliyon mu? Başka yere gitti iş, bambaşka yere gitti. Daha ne kadar daha böyle devam edecek o da belli değil. Fare de aç, aslan da.", "kaynak": "Bir Başkadır"},
        ],
    },
    "Edebiyat": {
        "Kolay": [
            {"soz": "İnsanların arasına karış biraz.", "kaynak": "Tutunamayanlar , Oğuz Atay"},
            {"soz": "Her kitapta kendimizi okuruz.", "kaynak": "Bu ülke , Cemil Meriç"},
            {"soz": "Ne yani böylesi korkunç bir dünyanın bir de cehennemi mi var?", "kaynak": "Pia Mater , Serkan Karaismailoğlu "},
            {"soz": "Kıvılcımı söndürmeyen ateşi zapt edemez.", "kaynak": "İnsan neyle yaşar , Lev Tolstoy"},
            {"soz": "Kuyuya tükürme gün gelir içersin derler.", "kaynak": "Suç ve Ceza , Dostoyevski"},
        ],
        "Orta": [
            {"soz": "Özgürlüğün temelinde itaatsizlik yatar , itaat edenlerden ancak köle olur.", "kaynak": "Gece yarısı kütüphanesi , Matt Haig"},
            {"soz": "Bütün mutlu aileler birbirine benzer; her mutsuz ailenin ise kendine özgü bir mutsuzluğu vardır.", "kaynak": "Anna Karenina , Lev Tolstoy"},
            {"soz": "Hayatta en zor şey vazgeçmek değil , her şeyini kaybettikten sonra bile yeniden sevmeye cesaret etmektir.", "kaynak": "Yaşamak , Yu Hua"},
            {"soz": "Eğer katıksız türkçe konuşacağım diye tutturursanız 'hiçbir şey' diyemezsiniz çünkü 'hiç' farsça 'şey' ise arapçadır", "kaynak": "Neyi kaybettiğini hatırla , İsmet Özel"},
             {"soz": "Kalbimiz kırıldığında aslında acıyan yer kalbimiz değil , beynimizin o duyguyu işleyen bölgeleridir; ama suçu hep kalbe atarız", "kaynak": "Kadın Beyni Erkek Beyni , Serkan Karaismailoğlu"},
        ],
        "Zor": [
            {"soz": "Hayat dediğimiz şey , aslında insanın kendi hayalleriyle gerçeklerin sert kayaları arasında sıkışıp kalmasından ibarettir. Gençken dünyayı değiştireceğimizi sanırız , yaşlandıkça ise dünyanın bizi değiştirmesine izin vermemek için sessizce direniriz.", "kaynak": "Martin Eden , Jack London"},
            {"soz": "İnsanlar birbirlerinin yüzüne bakıyor ama kimse kimsenin içindeki fırtınayı görmüyor. Herkes kendi küçük dünyasının gürültüsüne o kadar kapılmış ki , yanındaki insanın sessiz çığlığını duymaya bile vakit bulamıyor. Oysa bir insanı gerçekten anlamak , onun sustuğu yerleri dinlemekle başlar.", "kaynak": "Karamazov Kardeşler , Fyodor Dostoyevski"},
            {"soz": "Bazı acılar vardır ki , zaman geçse bile izi silinmez; sadece insan o acıyla birlikte yürümeyi öğrenir. Tıpkı eski bir yara gibi , hava her soğuduğunda sızlar ama sana hala hayatta olduğunu ve bir zamanlar gerçekten hissettiğini hatırlatır.", "kaynak": "Uğultulu tepeler , Emily Brontë"},
        ],
    },
    "Şiir": {
        "Kolay": [
            {"soz": "Kim istemez mutlu olmayı / ama mutsuzluğa da var mısın?", "kaynak": "Cemal Süreya , Sevda Sözleri , Mut(Suz)"},
            {"soz": "Ölmedim / hala yaşamaktayım.", "kaynak": "Bütün Şiirleri , Orhan Veli Kanık"},
            {"soz": "Bir tek pişanlığın gülü solmaz.", "kaynak": "Derin Kesik , Şükrü Erbaş"},
            {"soz": "Ölmedim , ama diri de değilim.", "kaynak": "İlahi Komedya Cehennem , Dante Alighieri"},
        ],
        "Orta": [
             {"soz": "İki olay var ki; doğum ve ölüm insan en önemlilerini görmedi.", "kaynak": "Benden Sonra Mutluluk , Özdemir Asaf"},
             {"soz": "Madem ki benim olmayacaktın , neden seni karşıma çıkardılar?", "kaynak": "Aşka Dair Nesirler , Ümit Yaşar Oğuzcan"},
             {"soz": "Alıp başımı gitmek isterdim isterdim ama , kalırdım. ", "kaynak": "Ben Ruhi Bey Nasılım , Edip Cansever"},
             {"soz": "Başkasının ekmeğinin ne denli tuzlu , başkasının merdiveninden çıkmanın ne denli zor olduğunu göreceksin.", "kaynak": "İlahi Komedya Cennet , Dante Alighieri" },
        ],
        "Zor": [
            {"soz": "Çok seviyorsun o çiçeği ama bir süre sonra ölüyor. Hatta sen çok su verdin diye ölüyor bazen. Bazı şeyler tam olarak böyle.", "kaynak": "Göğe Bakma Durağı , Turgut Uyar"},
            {"soz": "Bütün gerçeği söyle ama dolaylı söyle / başarı dolambaçlı yollarda gizlidir / bizim cılız hazzımız için fazla parlaktır / gerçeğin o görkemli sürprizi ", "kaynak": "Seçme Şiirler , Emily Dickinson"},
            {"soz": "Gözlerim gözünde aşkı seçmiyor / onlardan kalbime sevda geçmiyor / ben yordum ruhumu biraz da sen yor / çünkü bence şimdi herkes gibisin", "kaynak": "Bütün Şiirleri , Nazım Hikmet Ran"}
        ],
    },
    "Felsefe": {
        "Kolay": [
            {"soz": "Kendini bil.", "kaynak": "Delphi Tapınağı yazıtı"},
            {"soz": "İnsan her şeyin ölçüsüdür.", "kaynak": "Protagoras"},
        ],
        "Orta": [
            {"soz": "Düşünüyorum, öyleyse varım.", "kaynak": "Descartes"},
            {"soz": "Aynı nehirde iki kez yıkanılmaz.", "kaynak": "Herakleitos"},
        ],
        "Zor": [
            {"soz": "Bin millik yolculuk, tek adımla başlar.", "kaynak": "Lao Tzu"},
            {"soz": "Sorgulanmamış hayat yaşamaya değmez.", "kaynak": "Sokrates"},
            {"soz": "Bildiğim tek şey, hiçbir şey bilmediğimdir.", "kaynak": "Sokrates"},
        ],
    },
    "Kişisel gelişim": {
        "Kolay": [
            "Önce kendine inan.",
            "Her gün biraz daha iyi ol.",
            "Odaklan, çalış ve sabret.",
        ],
        "Orta": [
            "Hatalar en iyi öğretmenlerdir.",
            "Bugün başla, yarın geç olabilir.",
            "Vazgeçmediğin sürece kaybetmezsin.",
        ],
        "Zor": [
            "Konfor alanının dışında büyüme başlar.",
            "Küçük adımlar büyük değişimler getirir.",
            "Disiplin, motivasyondan daha güçlüdür.",
        ],
    },
    "Mitoloji": {
        "Kolay": [
            "Zeus tanrıların kralıdır.",
            "Herakles on iki görevi tamamladı.",
            "Odin bilgelik için bir gözünü feda etti.",
        ],
        "Orta": [
            "Minotor Girit labirentinde yaşardı.",
            "Truva Atı savaşın kaderini değiştirdi.",
            "Athena bilgelik ve savaş tanrıçasıdır.",
        ],
        "Zor": [
            "Prometheus insanlara ateşi armağan etti.",
            "İkarus güneşe fazla yaklaştığı için düştü.",
            "Medusa bakışıyla insanları taşa çevirirdi.",
            "Pandora kutuyu açınca dünyaya kötülükler yayıldı.",
        ],
    },
    "Oyun replikleri": {
        "Kolay": [
            {"soz": "Rüzgar uluyor.", "kaynak": "The Witcher 3: Wild Hunt"},
            {"soz": "Bitir işini!", "kaynak": "Mortal Kombat"},
            {"soz": "İntikam aptalların oyunudur.", "kaynak": "Red Dead Redemption 2"},
            {"soz": "Ölüm rüzgar gibidir; hep yanı başımda.", "kaynak": "League of Legends (Yasuo)"},
            {"soz": "Üzgün olma. Daha iyi ol.", "kaynak": "God of War (2018)"},
            {"soz": "Karanlıktan korkma. Bırak o senden korksun.", "kaynak": "Metro 2033"},
            {"soz": "Ölüm bir son değil , sadece yeni bir başlangıçtır.", "kaynak": "Dark Souls"},
            {"soz": "İyi geceler ve iyi şanslar.", "kaynak": "Dying Light"},
            {"soz": "Dayan ve hayatta kal.", "kaynak": "The Last of Us"},
        ],
        "Orta": [
            {"soz": "Ben de eskiden senin gibi bir maceracıydım. Ta ki dizime bir ok yiyene kadar.", "kaynak": "The Elder Scrolls V: Skyrim"},
            {"soz": "Bunu unutma. Bir gün , bir yerde ... Her ne olursa olsun seni tekrar bulacağım.", "kaynak": "The Last of Us Part II"},
            {"soz": "Neden hala buradayız? Sadece acı çekmek için mi?", "kaynak": "Metal Gear Solid V: The Phantom Pain"},
            {"soz": "Tanrıları öldürmenin bedelini çok ağır ödedim; öfkem beni kör etti ve sevdiğim her şeyi yok ettim.", "kaynak": "God of War (2018)"},
            {"soz": "Şirketler sadece paranı değil, ruhunu ve anılarını da satın alır; o yüzden kendi benliğinden asla vazgeçme.", "kaynak": "Cyberpunk 2077"},
            {"soz": "Aynı şeyi tekrar tekrar yapıp her seferinde farklı bir sonuç beklemek,  deliliğin en saf tanımıdır.", "kaynak": "Far Cry 3"},
        ],
        "Zor": [
            {"soz": "Kötülük kötülüktür. Daha azı daha çoğu ya da ortası yoktur. İkisi arasında seçim yapmam gerekirse , hiç seçmemeyi tercih ederim", "kaynak": "The Witcher 3: Wild Hunt"},
            {"soz": "İnsanlar ne kadar garip varlıklar; her zaman daha fazlasını isterler ama dileklerinin bedeli kapıya dayandığında suçu kadere atarlar.", "kaynak": "The Witcher 3: Wild Hunt"},
            {"soz": "Dünya artık kanunların , telgraf direklerinin ve medeniyetin eline geçti ; bizim gibi özgür ruhlu adamlara bu topraklarda yer kalmadı.", "kaynak": "Red Dead Redemption 2"},
            {"soz": "Öfke sana hiçbir zaman huzur getirmez çocuk , sadece içindeki boşluğu büyütür; Bu yüzden döngü burada bizimle birlikte bitmeli.", "kaynak": "God of War (2018)"},
            {"soz": "Eğer inandığın tek şey buysa , o zaman bu dünya senin gibiler için fazla küçük demektir; çünkü gerçek canavarlar kılıçla değil , insanın kendi kalbinde doğar.", "kaynak": "The Witcher 3: Wild Hunt"},
        ],
    },
    "Şarkı sözleri": {
        "Kolay": [
            {"soz": "Hadi , Olsun / Bölüşülsün şiirler , arkadaşlar , şehirler ", "kaynak": "Olsun , Sertab Erener"},
            {"soz": "İnsandan örülmüş duvarlar içindeyim", "kaynak": "Bak , Cem Kısmet (Pilli Bebek)"},
            {"soz": "Ben deli dolu biriyim , ama şu an sadece doluyum", "kaynak": "Galiba , Sagopa Kajmer"},
        ],
        "Orta": [
            {"soz": "Ne böyle senle ne de sensiz yazık , yaşanmıyor çaresiz", "kaynak": "Tükeneceğiz , Sezen Aksu"},
            {"soz": "Sil baştan başlamak gerek bazen / hayatı sıfırlamak", "kaynak": "Sil baştan , Şebnem Ferah"},
            {"soz": "Uğruna döktüğüm gözyaşlarım için / yağmurdan özür dilerim ", "kaynak": "Gül Güzeli , Leman Sam"},
            {"soz": "Gel etme / aşk , gururdan öte / nefret ede ede , sever mi insan böyle?", "kaynak": "Delirme , Fettah Can"},
        ],
        "Zor": [
            {"soz": "Simsiyah gecenin koynudayım , yapayalnız / uzaklarda bir yerlerde güneşler doğuyor", "kaynak": "Dönence , Barış Manço"},
            {"soz": "Yolum uzun , gör , güzelim / vakit doldu , ben gideyim / küçük yaşta ağlar oldum / fırtınamsın benim / sen estikçe ben titrerim", "kaynak": "Fırtınam , Hayko Cepkin"},
            {"soz": "Gitme , kal / ya da beni de yanına / al da kalmayayım / bir başıma bu diyarda / sensiz olamam , yapamam / beni de al yanına", "kaynak": "Gitme , Dolu Kadehi Ters Tut"},
        ],
    },
    "Bilim & Tarih": {
        "Kolay": [
            {"soz": "Bilim, organize edilmiş bilgidir; bilgelik ise organize edilmiş hayattır.", "kaynak": "Immanuel Kant"},
            {"soz": "Evrenin en anlaşılmaz yanı, insan zihni tarafından anlaşılabilir olmasıdır.", "kaynak": "Albert Einstein"},
            {"soz": "Biz yıldız tozundan yapıldık ve evrenin kendi kendini tanıma biçimiyiz.", "kaynak": "Carl Sagan"},
            {"soz": "Doğa acele etmez ama her şeyi tam zamanında tamamlar.", "kaynak": "Lao Tzu"},
            {"soz": "Geldik, gördük ve yendik.", "kaynak": "Jül Sezar"},
            {"soz": "Egemenlik kayıtsız şartsız milletindir.", "kaynak": "Jül Sezar"},
            {"soz": "Sanatsız kalan bir milletin hayat damarlarından biri kopmuş demektir.", "kaynak": "Mustafa Kemal ATATÜRK"},
            {"soz": "Tarih tekerrür etmez ama kendi içinde ürkütücü bir kafiye oluşturur.", "kaynak": "Mark Twain"},
            {"soz": "Ben başarısız olmadım, sadece işe yaramayan on bin yöntem keşfettim.", "kaynak": "Thomas Edison"},
        ],
        "Orta": [
            {"soz": "Bir insan için küçük bir adım, ancak insanlık tarihi için atılmış dev bir sıçrama.", "kaynak": "Neil Armstrong"},
            {"soz": "Hiç hata yapmamış bir insan, hayatı boyunca yeni bir şey denemeye cesaret edememiş demektir.", "kaynak": "Albert Einstein"},
            {"soz": "Eğer diğer insanlardan daha ileriyi görebildiysem, bunu yalnızca devlerin omuzlarında durmama borçluyum.", "kaynak": "Isaac Newton"},
            {"soz": "Şimdiki zaman onların olabilir ama gelecek, uğrunda bu kadar çok çalıştığım benim geleceğimdir.", "kaynak": "Nikola Tesla"},
            {"soz": "Büyük imparatorluklar dışarıdan gelen ordularla değil, kendi içlerinden çürüyerek yıkılırlar.", "kaynak": "Will Durant"},
            {"soz": "Bana yeterince uzun bir kaldıraç ve sağlam bir dayanak noktası verin, dünyayı yerinden oynatayım.", "kaynak": "Arşimet"},
            {"soz": "Coğrafya kaderdir; çünkü bir toplumun yaşadığı toprak, onun karakterini ve tarihini şekillendirir.", "kaynak": "İbn Haldun"},
        ],
        "Zor": [
            {"soz": "Hayal gücü bilgiden daha önemlidir ; çünkü bilgi bildiklerimizle sınırlıdır, hayal gücü ise bütün dünyayı kapsar ve gelişimin gerçek kaynağıdır.", "kaynak": "Albert Einstein"},
            {"soz": "Hayatta hiçbir şeyden korkulmaz, sadece anlaşılması gerekir; şimdi daha fazla anlama ve bilinmeyenden daha az korkma zamanıdır.", "kaynak": "Marie Curie"},
            {"soz": "Hürriyet ve istiklal benim karakterimdir ; ben milletimin ve büyük ecdadımın en kıymetli mirası olan bağımsızlık aşkıyla dolu bir adamım.", "kaynak": "Mustafa Kemal ATATÜRK"},
            {"soz": "Savaşta zafer kazanmak için düşmanı yenmek gerekir ama barışı kalıcı olarak kazanmak için önce cehaleti yenmek şarttır.", "kaynak": "Mustafa Kemal ATATÜRK"},
            {"soz": "Zafer, zafer benimdir diyebilenindir; başarı ise başaracağım diye başlayarak sonunda başardım diyebilenin ve yolundan dönmeyenin hakkıdır.", "kaynak": "Mustafa Kemal ATATÜRK"},
            {"soz": "Yıldızlara bakmayı unutmayın, ayaklarınızın altına değil; gördüğünüz şeyin ne anlam ifade ettiğini merak edin ve evreni sorgulamaktan vazgeçmeyin.", "kaynak": "Stephen Hawking"},
            {"soz": "Bilimin sınırları yoktur; bir soruyu yanıtladığımız her an, ufukta keşfedilmeyi bekleyen on yeni soru ve yeni bir yolculuk belirir.", "kaynak": "Carl Sagan"},
            {"soz": "Hakikat, güneş gibidir; üzerine ne kadar toprak atarsanız atın, zamanı geldiğinde bütün engelleri aşarak eninde sonunda aydınlığa çıkar.", "kaynak": "Émile Zola"},
            {"soz": "İnsan zihni tıpkı bir paraşüt gibidir; kapalı kaldığı sürece hiçbir işe yaramaz, ancak açıldığında sahibini güvenle yeni ufuklara taşır.", "kaynak": "Thomas Dewar"},
        ],
    },
}

# Aynı oturumda aynı sözün tekrar gelmemesi için
KULLANILAN_SOZLER = set()


# ----------------------------------------------------------------------
# YARDIMCI FONKSİYONLAR
# ----------------------------------------------------------------------

def buyut(metin):
    """Türkçe kurallarına uygun büyük harfe çevirir (i -> İ, ı -> I)."""
    return metin.replace("i", "İ").replace("ı", "I").upper()


def sadelestir(metin):
    """Komutları Türkçe karakterlerden bağımsız karşılaştırmak için kullanılır."""
    donusum = str.maketrans("çğıöşüÇĞİÖŞÜI", "cgiosucgiosui")
    return metin.translate(donusum).lower().strip()


def sure_yaz(saniye):
    """Saniyeyi dakika:saniye biçimine çevirir."""
    saniye = int(saniye)
    return f"{saniye // 60:02d}:{saniye % 60:02d}"


def skor_dosya_yolu():
    """skorlar.json dosyasının yolunu döndürür (Jupyter'de __file__ yoktur)."""
    try:
        klasor = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        klasor = os.getcwd()
    return os.path.join(klasor, "skorlar.json")


def soz_metni_al(oge):
    """Söz öğesi str veya dict ('soz', 'kaynak') olabilir; metni döndürür."""
    return oge["soz"] if isinstance(oge, dict) else oge

def sozleri_denetle():
    for kat, zorluklar in SOZLER.items():
        for zorluk, liste in zorluklar.items():
            for oge in liste:
                soz = soz_metni_al(oge)
                if not soz.strip():
                    print(f"BOŞ söz: {kat}/{zorluk}")
                elif any(c.isalpha() and c not in ALFABE for c in buyut(soz)):
                    print(f"Geçersiz harf: {kat}/{zorluk}: {soz}")

# ----------------------------------------------------------------------
# SKOR TABLOSU
# ----------------------------------------------------------------------

def skorlari_yukle():
    """Skorları dosyadan okur. Dosya yoksa veya bozuksa boş liste döner."""
    try:
        with open(skor_dosya_yolu(), "r", encoding="utf-8") as dosya:
            return json.load(dosya)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def skor_kaydet(isim, puan, kategori, zorluk, sure):
    """Yeni skoru listeye ekler ve dosyaya yazar."""
    skorlar = skorlari_yukle()
    skorlar.append({
        "isim": isim,
        "puan": puan,
        "kategori": kategori,
        "zorluk": zorluk,
        "sure": int(sure),
        "tarih": datetime.now().strftime("%d.%m.%Y"),
    })
    try:
        with open(skor_dosya_yolu(), "w", encoding="utf-8") as dosya:
            json.dump(skorlar, dosya, ensure_ascii=False, indent=2)
    except OSError:
        print("Uyarı: Skor dosyasına yazılamadı.")


def skor_tablosunu_goster():
    """En yüksek 10 skoru tablo halinde gösterir (isteğe bağlı zorluğa göre)."""
    print("\nHangi tablo gösterilsin?")
    print("  0) Tümü   1) Kolay   2) Orta   3) Zor")
    secim = input("Seçim > ").strip()

    skorlar = skorlari_yukle()
    baslik = "TÜM ZORLUKLAR"
    if secim in ZORLUKLAR:
        ad = ZORLUKLAR[secim]["ad"]
        skorlar = [s for s in skorlar if s["zorluk"] == ad]
        baslik = ad.upper()

    skorlar.sort(key=lambda s: s["puan"], reverse=True)

    print(f"\n=== SKOR TABLOSU ({baslik}) ===")
    if not skorlar:
        print("Henüz kayıtlı skor yok. İlk rekoru sen kır!")
        return

    print(f"{'Sıra':<5}{'İsim':<15}{'Puan':<7}{'Kategori':<17}{'Zorluk':<8}{'Süre':<7}{'Tarih'}")
    print("-" * 72)
    for sira, s in enumerate(skorlar[:10], start=1):
        kat = s.get("kategori", "-")
        print(f"{sira:<5}{s['isim']:<15}{s['puan']:<7}{kat:<17}{s['zorluk']:<8}"
              f"{sure_yaz(s['sure']):<7}{s['tarih']}")


# ----------------------------------------------------------------------
# OYUN MANTIĞI
# ----------------------------------------------------------------------

def sifre_tablosu_uret():
    """
    Alfabeyi karıştırarak şifre tablosu üretir.
    Hiçbir harf kendisine eşlenmez (A->A gibi durumlar olmaz).
    """
    while True:
        karisik = list(ALFABE)
        random.shuffle(karisik)
        if all(duz != sifreli for duz, sifreli in zip(ALFABE, karisik)):
            return dict(zip(ALFABE, karisik))


def soz_sec(kategori, zorluk_adi):
    """Kategori ve zorluğa uygun, bu oturumda henüz çıkmamış bir söz seçer."""
    tum_liste = SOZLER[kategori][zorluk_adi]
    havuz = [s for s in tum_liste if soz_metni_al(s) not in KULLANILAN_SOZLER]
    if not havuz:  # hepsi çıktıysa baştan başla
        KULLANILAN_SOZLER.difference_update(soz_metni_al(s) for s in tum_liste)
        havuz = tum_liste[:]

    secilen = random.choice(havuz)
    metin = soz_metni_al(secilen)
    kaynak = secilen.get("kaynak") if isinstance(secilen, dict) else None
    if kaynak:
        kaynak = " ".join(kaynak.split()).replace(" ,", ",")
    KULLANILAN_SOZLER.add(metin)
    # Noktalama işaretinden önceki fazla boşlukları temizle ("Sevgi , zaman" -> "Sevgi, zaman")
    metin = re.sub(r"\s+([,.;:?!])", r"\1", " ".join(metin.split()))
    return metin, kaynak


def oyun_hazirla(kategori, zorluk_anahtari):
    """Yeni bir oyun için tüm durum bilgilerini bir sözlükte toplar."""
    ayar = ZORLUKLAR[zorluk_anahtari]
    ham_soz, kaynak = soz_sec(kategori, ayar["ad"])
    duz_metin = buyut(ham_soz)

    tablo = sifre_tablosu_uret()                       # düz harf -> şifreli harf
    sifreli_metin = "".join(tablo.get(c, c) for c in duz_metin)
    cozum = {sifreli: duz for duz, sifreli in tablo.items()}  # şifreli -> düz

    durum = {
        "kategori": kategori,
        "kaynak": kaynak,
        "zorluk": ayar["ad"],
        "carpan": ayar["carpan"],
        "duz": duz_metin,
        "sifreli": sifreli_metin,
        "cozum": cozum,
        "tahmin": {},            # oyuncunun eşleşmeleri: şifreli -> düz
        "kilitli": set(),        # değiştirilemeyen (açık/ipucu) harfler
        "ipucu_hakki": ayar["ipucu"],
        "ipucu_kullanilan": 0,
        "kontrol_sayisi": 0,
        "hata": 0,
        "baslangic": time.time(),
    }

    # Oyun başında bedava açılan harfler
    harfler = list(sifreli_harfler(durum))
    for harf in random.sample(harfler, min(ayar["acik_harf"], len(harfler))):
        durum["tahmin"][harf] = cozum[harf]
        durum["kilitli"].add(harf)

    return durum


def sifreli_harfler(durum):
    """Şifreli metinde geçen harflerin kümesini döndürür."""
    return {c for c in durum["sifreli"] if c in ALFABE}


def kazandi_mi(durum):
    """Metindeki tüm harfler doğru eşleştirildi mi?"""
    return all(durum["tahmin"].get(h) == durum["cozum"][h]
               for h in sifreli_harfler(durum))


def puan_hesapla(durum, sure):
    """
    Puan = (1000 - süre(sn) - 25*hata - 100*ipucu - 50*kontrol) * zorluk çarpanı
    Puan en az 100 (çarpan öncesi) olur.
    """
    ham = (1000 - int(sure)
           - 25 * durum["hata"]
           - 100 * durum["ipucu_kullanilan"]
           - 50 * durum["kontrol_sayisi"])
    return max(ham, 100) * durum["carpan"]


# ----------------------------------------------------------------------
# EKRAN
# ----------------------------------------------------------------------

def ekrani_goster(durum):
    """Şifreli metni ve oyuncunun şu ana kadarki çözümünü gösterir."""
    gecen = time.time() - durum["baslangic"]
    print("\n" + "=" * 60)
    print(f"Kategori: {durum['kategori']} | Zorluk: {durum['zorluk']} | "
          f"Süre: {sure_yaz(gecen)} | İpucu: {durum['ipucu_hakki']} | "
          f"Hata: {durum['hata']}")
    print("=" * 60 + "\n")

    # Kelimeleri satırlara böl (kelime ortadan bölünmez)
    kelimeler = durum["sifreli"].split()
    satirlar, mevcut, uzunluk = [], [], 0
    for kelime in kelimeler:
        yeni_uzunluk = uzunluk + len(kelime) + (1 if mevcut else 0)
        if mevcut and yeni_uzunluk > SATIR_GENISLIGI:
            satirlar.append(mevcut)
            mevcut, yeni_uzunluk = [], len(kelime)
        mevcut.append(kelime)
        uzunluk = yeni_uzunluk
    if mevcut:
        satirlar.append(mevcut)

    # Her satırda üstte şifreli harfler, altta oyuncunun tahminleri
    for satir in satirlar:
        ust = "   ".join(" ".join(k) for k in satir)
        alt = "   ".join(
            " ".join(durum["tahmin"].get(c, "_") if c in ALFABE else c for c in k)
            for k in satir
        )
        print(ust)
        print(alt)
        print()

    kullanilan = set(durum["tahmin"].values())
    kalan = [h for h in ALFABE if h not in kullanilan]
    print("Henüz atanmamış harfler:", " ".join(kalan))


def yardim_goster():
    print("""
KOMUTLAR
  K=A veya K A  -> Şifreli K harfini A olarak ata (örn: M=E)
  sil K         -> K harfine yaptığın atamayı sil
  ipucu         -> Rastgele bir harfi aç (hak sınırlı)
  kontrol       -> Yanlış atamaları bul ve sil (-50 puan, hata sayılır)
  frekans       -> Şifreli metindeki harflerin kaç kez geçtiğini göster
  yardim        -> Bu listeyi göster
  pes           -> Oyunu bırak ve cevabı gör

PUANLAMA
  Puan = (1000 - süre(sn) - 25 x hata - 100 x ipucu - 50 x kontrol) x çarpan
  Çarpan: Kolay x1, Orta x2, Zor x3
""")


def nasil_oynanir():
    print("""
NASIL OYNANIR?
Oyun, seçtiğin kategoriden bir sözün her harfini başka bir harfle değiştirir.
Aynı harf her zaman aynı harfe dönüşür ve hiçbir harf kendine dönüşmez.
Amaç, hangi şifreli harfin hangi gerçek harfe karşılık geldiğini bulmaktır.

İpuçları:
- Türkçede en sık geçen harfler genelde A, E, İ, R, L, N'dir.
- 'frekans' komutuyla en çok geçen şifreli harfleri görebilirsin.
- Tek harfli veya kısa kelimelere dikkat et (ör. 'BİR', 'DE', 'Mİ').
- Tüm harfleri doğru eşleştirirsen oyunu kazanırsın.
""")
    yardim_goster()


# ----------------------------------------------------------------------
# KOMUTLAR
# ----------------------------------------------------------------------

def harf_ata(durum, sifreli, duz):
    """Oyuncunun yaptığı 'şifreli = düz' atamasını kontrol edip uygular."""
    if sifreli not in sifreli_harfler(durum):
        print(f"{sifreli} harfi şifreli metinde yok.")
        return
    if sifreli in durum["kilitli"]:
        print(f"{sifreli} harfi zaten açık, değiştirilemez.")
        return
    for baska, atanan in durum["tahmin"].items():
        if atanan == duz and baska != sifreli:
            print(f"{duz} harfi zaten {baska} harfine atanmış. "
                  f"Önce 'sil {baska}' yazmalısın.")
            return
    durum["tahmin"][sifreli] = duz


def harf_sil(durum, sifreli):
    if sifreli not in durum["tahmin"]:
        print(f"{sifreli} harfine atama yapılmamış.")
    elif sifreli in durum["kilitli"]:
        print(f"{sifreli} harfi açık (ipucu), silinemez.")
    else:
        del durum["tahmin"][sifreli]


def ipucu_ver(durum):
    """Henüz doğru bilinmeyen rastgele bir harfi açar."""
    if durum["ipucu_hakki"] <= 0:
        print("İpucu hakkın kalmadı!")
        return
    bilinmeyen = [h for h in sifreli_harfler(durum)
                  if durum["tahmin"].get(h) != durum["cozum"][h]]
    if not bilinmeyen:
        print("Açılacak harf kalmadı.")
        return

    sifreli = random.choice(bilinmeyen)
    duz = durum["cozum"][sifreli]
    # Aynı düz harf başka bir (yanlış) harfe atanmışsa o atamayı kaldır
    for baska in [k for k, v in durum["tahmin"].items() if v == duz and k != sifreli]:
        del durum["tahmin"][baska]
    durum["tahmin"][sifreli] = duz
    durum["kilitli"].add(sifreli)
    durum["ipucu_hakki"] -= 1
    durum["ipucu_kullanilan"] += 1
    print(f"İpucu: {sifreli} harfi aslında {duz}.")


def kontrol_et(durum):
    """Yanlış atamaları bulur, siler ve hata sayısına ekler."""
    durum["kontrol_sayisi"] += 1
    yanlislar = [k for k, v in durum["tahmin"].items()
                 if k not in durum["kilitli"] and v != durum["cozum"][k]]
    for k in yanlislar:
        del durum["tahmin"][k]
    durum["hata"] += len(yanlislar)
    if yanlislar:
        print(f"{len(yanlislar)} yanlış atama bulundu ve silindi: "
              + " ".join(sorted(yanlislar)))
    else:
        print("Şu ana kadarki tüm atamalar doğru!")


def frekans_goster(durum):
    sayac = Counter(c for c in durum["sifreli"] if c in ALFABE)
    print("\nŞifreli harf frekansları (çoktan aza):")
    print("  " + "  ".join(f"{h}:{n}" for h, n in sayac.most_common()))


# ----------------------------------------------------------------------
# OYUN DÖNGÜSÜ
# ----------------------------------------------------------------------

def oyun_oyna(kategori, zorluk_anahtari):
    durum = oyun_hazirla(kategori, zorluk_anahtari)
    print(f"\n[{durum['kategori']} - {durum['zorluk']}] modu başladı! Komutlar için 'yardim' yaz.")

    while True:
        ekrani_goster(durum)
        giris = input("\nKomut > ").strip()
        if not giris:
            continue

        parcalar = giris.replace("=", " ").replace("-", " ").replace(">", " ") \
                        .replace(",", " ").split()
        komut = sadelestir(parcalar[0])

        # 1) Tek kelimelik komutlar
        if len(parcalar) == 1 and komut == "ipucu":
            ipucu_ver(durum)
        elif len(parcalar) == 1 and komut == "kontrol":
            kontrol_et(durum)
        elif len(parcalar) == 1 and komut == "frekans":
            frekans_goster(durum)
        elif len(parcalar) == 1 and komut == "yardim":
            yardim_goster()
        elif len(parcalar) == 1 and komut == "pes":
            print("\nPes ettin. Cevap:")
            print(durum["duz"])
            if durum["kaynak"]:
                print(f"Kaynak: {durum['kaynak']}")
            return

        # 2) 'sil K' komutu
        elif len(parcalar) == 2 and komut == "sil":
            harf = buyut(parcalar[1])
            if len(harf) == 1 and harf in ALFABE:
                harf_sil(durum, harf)
            else:
                print("Geçerli bir harf yazmalısın. Örnek: sil K")

        # 3) 'K A' veya 'K=A' ataması
        elif len(parcalar) == 2:
            sifreli, duz = buyut(parcalar[0]), buyut(parcalar[1])
            if len(sifreli) == 1 and len(duz) == 1 \
                    and sifreli in ALFABE and duz in ALFABE:
                harf_ata(durum, sifreli, duz)
            else:
                print("Anlaşılmadı. Örnek: K=A  (yardım için 'yardim' yaz)")
        else:
            print("Anlaşılmadı. Yardım için 'yardim' yaz.")

        # Her hamleden sonra kazanma kontrolü
        if kazandi_mi(durum):
            sure = time.time() - durum["baslangic"]
            puan = puan_hesapla(durum, sure)
            ekrani_goster(durum)
            print("\n*** TEBRİKLER, ŞİFREYİ ÇÖZDÜN! ***")
            print(f"Çözüm: {durum['duz']}")
            if durum["kaynak"]:
                print(f"Kaynak: {durum['kaynak']}")
            print(f"Süre: {sure_yaz(sure)} | Hata: {durum['hata']} | "
                  f"İpucu: {durum['ipucu_kullanilan']} | "
                  f"Kontrol: {durum['kontrol_sayisi']}")
            print(f"PUAN: {puan}")

            isim = input("\nSkor tablosu için ismin: ").strip()[:15] or "Anonim"
            skor_kaydet(isim, puan, durum["kategori"], durum["zorluk"], sure)
            print("Skorun kaydedildi!")
            return


def kategori_sec():
    kategoriler = list(SOZLER.keys())
    print("\nKATEGORİ SEÇ")
    for i, ad in enumerate(kategoriler, start=1):
        print(f"  {i:>2}) {ad}")
    print(f"  {len(kategoriler) + 1:>2}) Karışık (Rastgele)")

    secim = input("Seçim > ").strip()
    if secim.isdigit():
        idx = int(secim)
        if 1 <= idx <= len(kategoriler):
            return kategoriler[idx - 1]
        if idx == len(kategoriler) + 1:
            return random.choice(kategoriler)
    return None


def zorluk_sec():
    print("\nZORLUK SEÇ")
    for anahtar, ayar in ZORLUKLAR.items():
        print(f"  {anahtar}) {ayar['ad']:<6} - {ayar['acik_harf']} açık harf, "
              f"{ayar['ipucu']} ipucu, puan x{ayar['carpan']}")
    secim = input("Seçim > ").strip()
    return secim if secim in ZORLUKLAR else None


def main():
    sozleri_denetle()
    print("=" * 60)
    print("               K R İ P T O G R A M   O Y U N U")
    print("=" * 60)

    while True:
        print("\nANA MENÜ")
        print("  1) Yeni oyun")
        print("  2) Skor tablosu")
        print("  3) Nasıl oynanır?")
        print("  4) Çıkış")
        secim = input("Seçim > ").strip()

        if secim == "1":
            kategori = kategori_sec()
            if not kategori:
                print("Geçersiz kategori seçimi.")
                continue
            zorluk = zorluk_sec()
            if zorluk:
                oyun_oyna(kategori, zorluk)
            else:
                print("Geçersiz zorluk seçimi.")
        elif secim == "2":
            skor_tablosunu_goster()
        elif secim == "3":
            nasil_oynanir()
        elif secim == "4":
            print("Görüşürüz!")
            break
        else:
            print("Geçersiz seçim, 1-4 arasında bir sayı yaz.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nOyun kapatıldı.")


# In[ ]:


1

