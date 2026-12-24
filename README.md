# Trendyol Yorum Çekici (Selenium + BeautifulSoup + CSV)

Bu proje, `pandas` kullanmadan yalnızca Python standart kütüphaneleri (`csv`, `pathlib`, `time`) ile `selenium` ve `beautifulsoup4` kullanarak Trendyol ürün yorumları sayfasından ilk 20 müşteri yorumunu (puan ve yorum metni olarak) çekip CSV dosyasına kaydeder.

## Özellikler

* **Tam Metin Genişletme:** Sayfadaki *"Devamını Oku"* (`button.read-more`) düğmelerine tıklayarak kısaltılmış yorumları açar.
* **Puan Hesaplama:** `div.star-rating-star-container.review-stars` altındaki `div.star-rating-full-star` yapısına ve stil/boşluk (`padding-inline-end` vb.) değerlerine göre 1–5 aralığında puan çıkarır.
* **Gürültü ve Meta Filtreleme:** `BLOCKED_PHRASES` ve uzunluk kontrolü sayesinde *"kişiden alındı"*, *"onaylı alıcı"*, *"yorum yayınlama kriterleri"*, ürün başlıkları veya sıralama/filtre etiketleri gibi yorum olmayan metinleri ayıklar.
* **Kasmayan Çalışma Sırası:** Önce görünen yorumları ve puanları toplar; kaydırma ve sayfa/daha fazla geçiş adımlarını daha sonra çalıştırarak DOM güncellemesiyle kaydırmanın çakışmasını azaltır.
* **CSV ve Konsol Çıktısı:** Sonuçları `No`, `Puan` ve `Yorum` sütunlarıyla betiğin bulunduğu klasörde `yorumlar_tablosu.csv` (`utf-8-sig`) dosyasına yazar ve terminale tablo olarak basar.

## Gereksinimler

* Python 3.x
* Google Chrome ve uyumlu ChromeDriver (Selenium 4 ile otomatik sürücü yönetimi desteklenir)
* `selenium` ve `beautifulsoup4` paketleri

Kurulum:

```bash
pip install selenium beautifulsoup4
