# Profil görselleri

Bu paket `omer6167/omer6167` deposundaki mevcut dosyaların üzerine eklenmek için hazırlandı. Yılanı üreten `.github/workflows/main.yml` ve `output` dalı yerinde kalır. Yeni iş akışı `.github/workflows/profile.yml` görsellerini ayrı bir `profile-live` dalında tutar.

## İlk çalıştırma

1. Dosyalar `main` dalına eklendiğinde **Istanbul and activity** çalışır. GitHub Actions etkin olmalı ve iş akışına depoya yazma yetkisi verilebilmelidir. Özel erişim anahtarı gerekmez.
2. İlk çalıştırma `profile-live` dalını oluşturur. Bu adım bitene kadar kapak, rota ve istatistik bağlantıları boş görünebilir.
3. Sonraki çalıştırmalar yalnızca değişen görselleri günceller. Elle yenilemek için Actions sekmesinde **Istanbul and activity** iş akışını açıp **Run workflow** seçilebilir.

## Saat ve tema

İstanbul saatine göre 07.00–17.00 gündüz, 17.00–20.00 gün batımı, diğer saatler gece olarak ayarlandı. Bunlar sabit aralıklardır. Çalışma planı 07.07, 13.07, 17.07, 20.07 ve 23.07. GitHub’ın iş sırası ve görsel önbelleği geçişleri geciktirebilir. [GitHub zamanlama belgeleri](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

Kapak için `assets/istanbul-day.png`, `assets/istanbul-sunset.png` veya `assets/istanbul-night.png` seçilir. Her iki temada da aynı sahne gösterilir. README, `profile-live` dalındaki `istanbul-dark.png` dosyasını kullanır. Eski GIF bağlantıları çalışmaya devam eder.

Yazı ve rota, GitHub'ın açık ve koyu tema tercihlerine uyum sağlar. Azaltılmış hareket tercihinde sabit sürümleri gösterilir.

## Veriler

- Rota son 91 günü yedişer günlük 13 bölüme ayırır. Etiketler haftanın son tarihini gösterir. Yükseklik ve hız haftalık toplamın kareköküyle ölçeklenir.
- Toplam ve seriler hesabın açılışından itibaren herkese açık katkı takviminden gelir. Bugün henüz katkı yoksa dün biten seri gün sonuna kadar korunur. Yıllık ölçümler son 365 günü kapsar.
- Dil oranları herkese açık, çatallanmamış depolardaki kod boyutuna dayanır. Commit sayısı herkese açık GitHub aramasının son 365 gündeki yazar eşleşmeleridir. Bunlar profil takvimindeki toplam katkılardan farklı olabilir. PR ve issue sayıları tüm dönem içindir.
- GitHub veri biçimi değişir veya ağ isteği başarısız olursa iş akışı son üretilmiş dosyaları korur ve hatayı bildirir. İlk çalıştırma için `assets/initial` içinde yedekler vardır.
- Kupa çizimleri yereldir. Açılır bölümdeki üç özgün kart ile profil sayacı harici servislerden yüklenir.

Yerel üretim için depo kökünde Python 3.11 veya üstü ve IANA saat dilimi verisi bulunan bir ortamda `python3 tools/render.py live` çalıştırılabilir.
