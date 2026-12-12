# FilamentMath: 3D baskı hesap sitesi

İngilizce, ücretsiz 3D baskı hesap araçları sitesi. Python ile statik olarak üretilir, GitHub Pages'te ücretsiz yayınlanır, hesaplar tarayıcıda yapılır.

## İçinde ne var
- 12 hesap aracı, malzeme tablosu, ana sayfa, araç listesi, About, Contact, Privacy, Terms ve 404 sayfası (19 sayfa)
- `sitemap.xml` ve `robots.txt`, Search Console için hazır
- Her araç sayfasında formül, çözülmüş örnek, sık sorulanlar ve ilgili araçlar
- Girilen değerler ziyaretçinin tarayıcısında saklanır, sonuç kopyalanabilir

## Dosyalar
- `content.py`: sayfa metinleri ve hesap alanları
- `build.py`: siteyi üretir; en üstteki ayarlar canlıya çıkmadan önce doldurulur
- `static/calc-core.js`: hesap formülleri
- `static/app.js`: form, kaydetme, kopyalama
- `static/style.css`: tasarım
- `tests/test_calc.js`: formülleri plandaki örneklerle test eder

## Komutlar
```
python3 build.py              # dist/ klasörüne canlı site
python3 build.py --preview    # preview/ klasörüne bilgisayarda açılabilen sürüm
node tests/test_calc.js       # hesap testleri
```

## Canlıya çıkmadan önce
1. Alan adını al. Başka bir ad alırsan `build.py` içindeki `SITE_NAME` ve `BASE_URL` değişir.
2. `build.py` içinde `CNAME` ve `CONTACT_EMAIL` doldurulur.
3. Depo: `misutea16/filamentmath`. Ücretsiz hesapta GitHub Pages yalnızca herkese açık depolarda çalışıyor, bu yüzden Settings > General > Danger Zone > Change visibility ile herkese açık yapılır.
4. Kaynak kod `main` dalında, üretilmiş site `gh-pages` dalında durur. Settings > Pages'te kaynak olarak "Deploy from a branch", `gh-pages` / (root) seçilir.
5. Alan adının DNS ayarlarını GitHub Pages'e yönlendir, Makine Hesap'taki gibi.
6. Search Console'da siteyi doğrula ve `sitemap.xml` gönder.
7. AdSense onayı gelince yayıncı kimliği `ADSENSE_CLIENT` alanına yazılır, site yeniden üretilir.
