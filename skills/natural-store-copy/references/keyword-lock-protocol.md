# Keyword-Lock (Anahtar Kelime Kilidi) Protokolü

Doğal dil yazımı ASO performansından **asla ödün vermez**. Bu protokol, AI klişelerini temizlerken yüksek değerli mağaza anahtar kelimelerinin %100 korunmasını sağlar.

---

## 1. Temel İlke: Kilitli Kelime Dokunulmazdır

Bir metni yazmadan veya düzenlemeden önce şu 3 kilit grubunu ayır:

1. **Tier-1 Kilitli Kelimeler (Title + Subtitle / Short Desc):**
   - Mağaza arama algoritmasının en ağır puan verdiği ana kelimeler.
   - Bu kelimeler **birebir** (tam eşleşme) korunur. Eş anlamlısıyla değiştirilmez.
   - Apple'da Title ve Subtitle arasında kelime tekrarı yapılmaz; Google Play'de de gereksiz tekrar yerine tamamlayıcı kelime seçilir.
2. **Tier-2 Kilitli Kelimeler (Google Play Full Description + Apple Screenshot Captions):**
   - Google Play tam açıklamasında doğal cümle akışı içinde **%2–%3 toplam hedef yoğunluğu** (tekil bir kelime %5'i geçmeden) ile geçmelidir.
   - Apple ekran görüntüsü başlıklarında (Haziran 2025'ten beri indeksleniyor) kısa ve doğal fayda cümlelerinin içine yerleştirilir.
3. **Tier-3 Gizli Anahtar Kelimeler (Apple 100-Byte Keywords Field):**
   - Kullanıcıya görünmez; tamamen virgülle ayrılmış, boşluksuz, tekil, Title/Subtitle'da geçmeyen kelimelerden oluşur (`merge,puzzle,offline,castle,dragon`).
   - Bu alanda doğal cümle kuralı değil **100 byte optimizasyonu** geçerlidir.

---

## 2. Kilitli Kelimeyi Doğal Cümleye Yerleştirme Tekniği

- **Yanlış (Keyword Stuffing / Yapay Sıkıştırma):**
  > *"Bu çevrimdışı bulmaca oyunu, en iyi blok bulmaca ve zeka oyunu deneyimini sunar."*
- **Doğru (Doğal Akış + %100 Kilitli Kelime):**
  > *"Metroda ya da uçakta internet aramadan aç: bu çevrimdışı bulmaca oyununda tahtayı temizlemek için her hamleyi önceden kur. 150 aşamalı blok bulmaca modunda günlük zeka oyunu rutinini 5 dakikada tamamla."*
  - Korunan kilit kelimeler: `çevrimdışı`, `bulmaca`, `blok bulmaca`, `zeka oyunu` (hepsi aynen duruyor, sıfır AI klişesi!).

- **İstisna Kuralı (Kilitli Kelime Yasak Listesinde Çakışırsa):**
  - Eğer kullanıcının veya kategorinin gerçek bir yüksek hacimli anahtar kelimesi (örneğin `realm` bir RPG oyun adında/türünde, veya `journey` bir macera oyununda) `LOCKED_KEYWORDS` içindeyse, **Keyword-Lock her zaman önceliklidir** — o kelime korunur, etrafındaki diğer AI klişeleri temizlenir.

---

## 3. Zorunlu Doğrulama Komutu (`lint-copy`)

Her taslak üretildikten sonra mutlaka otomatik denetleyici çalıştırılır:

```powershell
# Türkçe Google Play tam açıklama doğrulaması:
.\.venv\Scripts\python.exe -m store_research.cli lint-copy `
  --lang tr `
  --field gp_description `
  --keywords "çevrimdışı,bulmaca,blok bulmaca,zeka oyunu" `
  --file "taslak_tr.txt"

# İngilizce Apple Subtitle doğrulaması:
.\.venv\Scripts\python.exe -m store_research.cli lint-copy `
  --lang en `
  --field apple_subtitle `
  --keywords "merge,puzzle,offline" `
  --text "Offline Merge & Logic Puzzle"
```

### Geçiş Kriterleri (`PASS`)
- [ ] Eksik kilitli anahtar kelime: **0**
- [ ] Uzun/orta tire (`—` / `–`) sayısı: **0**
- [ ] Karakter / byte limiti ihlali: **0**
- [ ] Yasaklı AI klişesi veya yapısal AI kalıbı: **0**
- [ ] Türkçe `sen` / `siz` hitap karışıklığı: **0**
- [ ] Doğallık skoru (Naturalness Score): **≥ 80 / 100**
