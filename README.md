# Kozmetik mağazasında ürün önerisi

Bir ürün kodu seçildiğinde en çok üç alternatif öneri sıralanır. Apriori aynı alışverişteki birlikte satın almaya, ürün tabanlı işbirlikçi filtreleme aynı müşterilerin farklı alışverişlerini de içeren alıcı benzerliğine bakar. Öneriler seçili ürüne bağlıdır. Oturum açan kişiye ait ayrı bir kullanıcı profili gerekmez.

## Çalıştırma

Python 3.12 ile bu klasörde bir terminal açın. Aşağıdaki komutları sırayla çalıştırın.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Uygulama yerel dosyalarla çalışır. Streamlit Community Cloud için ana dosya olarak `app.py` seçilir. `ozet/` klasörü ana dosyanın yanında kalmalıdır. Bu çalışmada uygulama ham veriyi indirmez ve model eğitmez. Ürün düzeyindeki özetleri okur. Ekranda kullanılan altı örneğin sonuçları aşağıdadır.

| Giriş | Deneme |
| --- | --- |
| 5809911 | Aynı üç öneri farklı sırada, A–D için açılıp kapatılabilir temsili adlar |
| 5901987 | Benovy markası ve apparel.glove kategorisinin Türkçe karşılığı olan Eldiven |
| 5809910 | İki yöntemde aynı liste |
| 5304 | Ortak öneri yok |
| 5586142 | Ürün tabanlı yöntem ayrı alışverişlerdeki iki ek alıcıyla sonuç üretir |
| 3929 | Tek alıcı ve tek oturum var. İki liste de boş |

Marka, kod, çevrilmiş kategori veya açıkken temsili adla arama yapılabilir. “Her müşteri tek sepet sayılırsa ne değişir?” bölümü aynı kosinüs hesabını oturum ve alıcı düzeyinde karşılaştırır. “Puanları adım adım hesapla” bölümü ilk kural için destek, güven ve kaldıracı, alıcılar için kosinüs hesabını gösterir. Marka eksikse ad tahmin edilmez.

## Ürünlerin adları nereden geliyor?

Kaggle dosyalarının dokuz sütununda ticari ürün adı ayrı bir alan olarak yer almaz. Ürün kodları uygulamada her zaman gösterilir. Detaylar için “Ürün adı ve kategori bilgisinin kaynağı” bölümünü açın.

- **Veri alanları.** Marka, ürün kodu ve yalnızca mevcutsa kategori bilgisi kaynak kayıtlardan gelir. Örneğin 5901987 için marka Benovy, ürün grubu `apparel.glove` olarak kayıtlıdır. “Eldiven” bu grubun çevirisidir. Model, beden ve renk bilinmez.
- **Sunum varsayımı.** A, B, C ve D aynı Grattol markasına ve 1602943681873052386 kategori kimliğine bağlıdır. Üç aylık satın alma kayıtlarında dördünün de en sık görülen fiyatı 5,24'tür. Bu ortaklıklar ürün adını belirlemez. [Üreticinin kataloğundaki](https://grattol.ru/) ürün gruplarından jel oje, yalnızca anlaşılır bir senaryo kurmak için seçildi. Markanın bu dört kodu doğruladığına dair bir kayıt yoktur.
- **Gösterim.** Gül kurusu (A · 5809911), bordo (B · 5809912), pudra pembesi (C · 5809910) ve lila (D · 5816170) adları ve renk işaretleri kurgusaldır. “Temsili adları göster” anahtarını kapatınca örnek adlar gizlenir. Önerilerin girdi kodları, sırası, puanları ve isabet sonuçları aynı kalır.
- **Veri bulunmayan durumlar.** Kategori açıklaması eksik ürünlere topluca isim verilmedi. Ham etiket güvenilir şekilde çevrilemiyorsa yalnızca kaynağındaki biçimi bilgi bölümünde gösterilir.

## Veri ve seçimler

- Kaynak [Michael Kechinov, eCommerce events history in cosmetics shop](https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-cosmetics-shop), [REES46](https://rees46.com/). Özgün dosyaların hakları veri sahiplerine aittir. Herkese açık uygulama için yalnızca ürün özetleri hazırlanmıştır.
- Kasım 2019 – Ocak 2020 satın almalarıyla hesaplama yapılmıştır. Alışveriş oturumu bir siparişe yaklaşık karşılık gelir. Ürünlerin birbirinin tamamlayıcısı olduğu garanti edilmez.
- 1–14 Şubat doğrulamasında her sorguda ilk üçte en az bir eşleşme aranmıştır. Yanıtsız sorgular da paydada sayılmıştır. Denenenler arasından %0,05 destek, %10 güven ve 5 ortak alıcı seçilmiştir. 15–29 Şubat test dönemidir.
- Liste sırası Apriori için güven, ürün tabanlı yöntem için kosinüs puanına göredir. Eşitlikte daha yüksek ortak sayı, sonra daha küçük ürün kodu öne geçer. İki puan doğrudan karşılaştırılmaz.

## Özet dosyaları

`katalog.csv` ürünlerin eğitim dönemi alıcı ve sepet sayılarını, tekil eşlenebildiğinde marka ve kategori kodlarını içerir. `apriori.csv`, `kullanici.csv` ve `oturum.csv` iki yöntemin ve kontrol hesabının ilk üç adayını içerir. `secim.json` eşik ve kapsam sonuçlarını, `ornek_ciftler.csv` örneklerin toplu sayımlarını verir. `urun_etiketleri.csv` kategori kodlarını, mevcut Türkçe karşılıkları ve ayrı bir alanda dört temsili adı taşır. CSV dosyaları UTF-8 ve noktalı virgül ayracı kullanır.

## Karşılaştırma ekranı

“İki yönteme eşit sayıda öneri hakkı verirsek ne olur?” bölümünde toplam sonuçlar ve eşit liste deneyleri görülebilir. `adil_test.csv` yalnız toplulaştırılmış test ölçümlerini içerir. Tüm testte ürün tabanlı yöntemin ilk üç isabeti %21,91 ve Apriori’nin %7,50’dir. İkisinin de yanıtladığı 23.360 sorguda, her sorguda listeler kısa olan kadar kesildiğinde oranlar sırasıyla %34,48 ve %37,37 olur. Denenen çalışma ortamında Streamlit 1.69.0 ve Python 3.12 kullanıldı.

İlk ayarlar ilk arama aralığında en çok isabet sağlayanlardır. Daha düşük eşiklerle de sonuç alınabilir. Sonradan yapılan doğrulama kontrolleri test sonuçları görüldükten sonra ayarları değiştirmek için kullanılmadı. Kod, marka ve puan örnekleri mevcut eğitim verisine aittir.
