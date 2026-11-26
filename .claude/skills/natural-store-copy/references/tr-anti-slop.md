# Türkçe (TR) Anti-AI-Slop, TDK Yazım ve Doğal Dil Kuralları

Türkçe App Store / Google Play mağaza metinleri, ekran görüntüsü başlıkları, video metinleri ve raporlar yazarken bu kılavuzu uygula.

---

## 1. Kesin Noktalama & TDK Yazım Kuralları

- **Uzun Tire (`—`) ve Orta Tire (`–`) KESİNLİKLE YASAK:**
  - Türkçe yapay zeka metinlerinin en belirgin işareti uzun tire (`—`) kullanımıdır. Hiç kullanma.
  - Yerine kısa cümle bölmesi (nokta), virgül veya parantez kullan. Standart kısa tire (`-`) yalnızca başlık ayırıcı (`Marka - Ana Kelime`) veya bileşik/aralık ifadelerde (`3-5 dakika`) kullanılabilir.
- **Büyük Harf (Title Case Tuzağı):**
  - İngilizcedeki gibi Türkçe ekran görüntüsü başlıklarında veya alt başlıklarda *Her Kelimenin Baş Harfini Büyük Yazma!*
  - Yanlış: `Kendi Kaleni İnşa Et Ve Düşmanları Yen` ❌
  - Doğru (TDK cümle düzeni): `Kendi kaleni inşa et, düşmanları yen` ✅
- **Bağlaç ve Ek Yazımı (TDK):**
  - **`de / da`:** Bağlaçsa ayrı (`Çevrimdışı da oynanır`), bulunma ekiyse bitişik (`Arenada savaş`). Cümleden çıkarınca anlam bozulmuyorsa ayrı yaz.
  - **`ki`:** Bağlaçsa ayrı (`öyle ki`, `demek ki`), ilgi/sıfat ekiyse bitişik (`eldeki`, `yoldaki`). Kalıplaşmış bitişik istisnalar: `sanki, oysaki, mademki, belki, halbuki, çünkü, meğerki, illaki`.
  - **`mi / mı / mu / mü`:** Soru eki her zaman ayrı yazılır (`Çevrimdışı çalışır mı?`), kendinden sonra gelen ek ona bitişir (`hazır mısın?`).
  - **Kesme İşareti (`'`):** Özel adlara gelen çekim ekleri ayrılır (`App Store'da`, `Google Play'de`, `İstanbul'da`); yapım ekleri ve kurum/kuruluş adlarına gelen ekler ayrılmaz (`Türkçede`, `Türk Dil Kurumuna`).
- **Ünlem (`!`) & Emoji Sınırı:**
  - Paragraf başına en fazla 1 ünlem. Google Play başlık ve kısa açıklamasında **0 ünlem, 0 emoji**.

---

## 2. Yasaklı Türkçe AI Klişeleri & Çeviri Kalıpları

Kilitli ASO anahtar kelimesi olmadığı sürece şu ifadeleri ASLA kullanma:

- **Yapay Zeka Şişirme Klişeleri:**
  - `benzersiz bir deneyim`, `eşsiz bir deneyim`, `unutulmaz bir deneyim`, `sürükleyici bir deneyim`
  - `dünyasına adım at`, `dünyasına dal`, `evrenine adım at`, `yolculuğa çık`
  - `sınırları zorla`, `bir üst seviyeye taşı`, `yeni bir boyut kazandır`, `yepyeni bir soluk`
  - `keşfetmeye hazır mısın`, `keşfetmeye hazır mısınız`, `maceraya hazır mısın`
  - `büyüleyici`, `kusursuz`, `üst düzey`, `devrim niteliğinde`, `çarpıcı`, `vazgeçilmez`, `son teknoloji`
  - `parmaklarının ucunda`, `parmaklarınızın ucunda`, `seni bekliyor`, `sizi bekliyor`
  - `hayallerindeki`, `daha önce hiç olmadığı gibi`, `sınırsız olanaklar`
- **Akademik / Robotik Geçiş Kalıpları:**
  - `günümüzde`, `günümüzün hızla değişen`, `dijital dünyada`, `bu bağlamda`, `sonuç olarak`, `öte yandan`, `bununla birlikte`, `ek olarak`, `dahası`, `ayrıca belirtmek gerekir ki`, `unutulmamalıdır ki`, `önem arz etmektedir`, `büyük bir öneme sahiptir`.
- **İngilizce Birebir Çeviri Kokusu (Calques):**
  - `günün sonunda` ❌ → `sonuçta` / `özetle` ✅
  - `anlam ifade ediyor` ❌ → `mantıklı` / `işe yarıyor` ✅
  - `sadece bir X değil, aynı zamanda Y` ❌ → Doğrudan Y'yi somut söyle ✅
  - `deneyim sunuyor` / `olanak tanıyor` ❌ → Doğrudan eylem fiili kullan (`kurarsın`, `hesaplar`, `kaydeder`) ✅
  - `ister yeni başlayan ister uzman ol` ❌ → Somut zorluk veya kullanım senaryosu yaz ✅

---

## 3. Türkçe Özne, Çatı ve Bağlaç Doğallığı

- **Gizli Özne (Pro-Drop) Kuralı:**
  - İngilizceden çeviri yapan AI, cümlelere gereksiz `Sen` / `Siz` zamiri yığar. Türkçede fiil çekimi özneyi zaten verir!
  - Kötü: *"Sen desteni kurarsın. Sen rakiplerini yenersin. Sen ödüller kazanırsın."* ❌
  - Doğal: *"Desteni kur, arenaya in, 3 dakikalık maçlarda kupaları topla."* ✅
- **Tek Hitap Tutarlılığı (`sen` vs `siz`):**
  - Oyunlar ve günlük uygulamalar için **sen** dili; finans, sağlık, iş/kurumsal uygulamalar için **siz** dili seç. Aynı metin içinde bir cümlede `sen` deyip sonraki cümlede `siz` deme!
- **Etken Çatı:**
  - Edilgen yapı (`tasarlanmıştır`, `sunulmaktadır`, `geliştirilmiştir`) mesafeli ve resmi durur. Etken ve canlı fiiller kullan (`hazırladık`, `çalışır`, `açılır`, `birleştir`).
- **Doğal Türkçe Bağlaç Çeşitliliği:**
  - Her paragrafı `Ayrıca,` veya `Bununla birlikte,` diye başlatma.
  - Şu doğal bağlaç ve geçişleri dönüşümlü kullan: `ama`, `fakat`, `üstelik`, `oysa`, `yine de`, `çünkü`, `bu yüzden`, `böylece`, `hem ... hem`, `ister ... ister`, `bir de`, `üstüne`, `derken`, `yoksa`.
  - Çoğu zaman hiç bağlaç koymadan, iki kısa cümleyi mantık sırasıyla art arda yazmak en doğal Türkçe akışını verir.

---

## 4. Kötü (AI Slop) vs İyi (Doğal Türkçe) Örnekleri

| Alan | AI Slop (Yasak) | Doğal Türkçe (Hedef) |
| :--- | :--- | :--- |
| **Kısa Açıklama (GP)** | *Benzersiz bir bulmaca deneyimi — sınırları zorlamaya hazır mısın!* | *İnternetsiz 150 bölümde blokları birleştir, kombo yap ve tahtayı temizle* |
| **Açıklama Girişi** | *Sadece bir bütçe uygulaması değil, aynı zamanda finansal özgürlüğünüzün anahtarı! Günümüzün hızla değişen dünyasında kusursuz bir deneyim sunar.* | *Harcamalarını 3 saniyede gir, ay sonunda paranın nereye gittiğini tek ekranda gör. Fiş fotoğrafı ekle, aylık limit koy, bütçeni aşmadan uyarı al.* |
| **Ekran Görüntüsü** | *Büyüleyici Dünyalara Adım Atın!* | *6 farklı haritada 150 bölüm* |
| **What's New** | *Sizlere daha kusursuz bir deneyim sunmak için çeşitli iyileştirmeler yapılmıştır.* | *Bölüm 42'deki donma hatasını düzelttik ve yeni gece haritasını ekledik.* |
