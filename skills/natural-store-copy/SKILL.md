---
name: natural-store-copy
description: >
  Write and edit natural, human-sounding English (EN) and Turkish (TR) App Store / Google Play
  store listings, screenshot captions, video scripts, and reports with ZERO AI slop (no em dashes,
  no cliché buzzwords, varied sentence rhythm, proper TDK / English connectors and grammar) while
  strictly preserving 100% of locked ASO keywords. Always use when drafting or refining any written
  store asset, description, caption, release note, or strategy document.
---

# Natural Store Copy & Anti-AI-Slop Skill (EN + TR + Keyword-Lock)

Bu skill, App Store ve Google Play için yazılan tüm metinlerin (**Başlık, Alt Başlık, Kısa Açıklama, Tam Açıklama, Promotional Text, What's New, Ekran Görüntüsü Başlıkları, Feature Graphic Metni, Video Kanca Metinleri ve İnceleme Raporları**) yapay zeka şablonlarından tamamen arınmış, akıcı, doğal İngilizce veya doğal Türkçe ile yazılmasını ve **kilitli ASO anahtar kelimelerinin tek harf kaybı olmadan korunmasını** garanti eder.

---

## Referans Dosyaları (Yazmadan Önce İlgili Dili Oku)

- **İngilizce kuralları & yasaklı kalıplar:** [references/en-anti-slop.md](references/en-anti-slop.md)
- **Türkçe kuralları, TDK yazım/bağlaç & yasaklı kalıplar:** [references/tr-anti-slop.md](references/tr-anti-slop.md)
- **Anahtar kelime kilidi (Keyword-Lock) protokolü:** [references/keyword-lock-protocol.md](references/keyword-lock-protocol.md)

---

## Değişmez 6 Altın Kural

1. **Uzun Tire (`—`) ve Orta Tire (`–`) KESİNLİKLE YASAK:**
   - Hiçbir mağaza metninde, ekran görüntüsü başlığında veya raporda `—` (em dash) veya `–` (en dash) kullanma.
   - Ara cümle veya vurgu için **nokta (yeni kısa cümle)**, **virgül** veya gerektiğinde **iki nokta** (sadece liste/etiket için, sahte drama için değil) kullan.
2. **Keyword-Lock (%100 Anahtar Kelime Koruması):**
   - Araştırmadan veya kullanıcıdan gelen kilitli ASO anahtar kelimeleri (`LOCKED_KEYWORDS`) doğallaştırma sırasında **ASLA silinmez, eş anlamlısıyla değiştirilmez veya bozulmaz**.
   - Anahtar kelimeyi cümlenin sonuna yapıştırma; fiilin doğrudan nesnesi veya doğal cümle parçası yap.
3. **Sıfır AI Klişesi & Çeviri Kokusu:**
   - İngilizcede `delve`, `elevate`, `unleash`, `seamless`, `realm`, `tapestry`, `embark`, `game-changer`, `dive into`, `not just X, it's Y` gibi kalıplar yasak.
   - Türkçede `benzersiz bir deneyim`, `dünyasına adım at`, `sınırları zorla`, `keşfetmeye hazır mısın`, `büyüleyici`, `kusursuz`, `bu bağlamda`, `bununla birlikte`, `öte yandan`, `sadece X değil, aynı zamanda Y`, `günün sonunda` gibi AI ve çeviri kalıpları yasak.
4. **Cümle Ritmi & Bağlaç Çeşitliliği (Burstiness):**
   - Arka arkaya aynı uzunlukta 3+ cümle kurma. Kısa ve vurucu bir cümleyi (4–7 kelime) somut bir açıklama cümlesiyle (12–20 kelime) dengele.
   - Paragrafları üst üste aynı bağlaçla (`Ayrıca`, `Bununla birlikte`, `Moreover`, `Additionally`) başlatma. Bağlaçları doğal konuşma dilinden seç ve çeşitlendir.
5. **Somutluk (Göster, Övme):**
   - Boş sıfat (`mükemmel`, `eşsiz`, `incredible`, `amazing`) yerine somut mekanik, sayı ve oyuncu faydası yaz: *"Eşsiz bir bulmaca deneyimi"* ❌ → *"150 elde tasarlanmış bölümde blokları birleştir, zincir kombolar kur"* ✅.
6. **Dil ve Platform Yazım Disiplini:**
   - **Türkçe:** TDK bağlaç/ek yazımı (`de/da`, `ki`, `mi` ayrı yazımı), gizli özne kullanımı (gereksiz `Sen/Siz` tekrarı yapma), metin boyunca tek hitap (`sen` veya `siz`), cümle düzeni büyük harf (İngilizce gibi Her Kelimeyi Büyük Başlatma!).
   - **İngilizce:** Doğal etken çatı (active voice), sade fiiller (`tracks`, `builds`, `unlocks`), gereksiz zarf (`simply`, `truly`, `effortlessly`) temizliği.
   - **Google Play Politikası:** Başlık ve kısa açıklamada emoji, BÜYÜK HARF, `#1`, `best`, `free`, `ücretsiz`, `en iyi`, `hemen indir` kullanma.

---

## Zorunlu 4 Adımlı Çalışma Akışı

1. **Kilitle (`LOCK`):** Hedef dil (`en` / `tr`), mağaza alanı (`apple_title`, `gp_short_desc`, `gp_description`, `caption` vb.), karakter/byte limiti ve zorunlu `LOCKED_KEYWORDS` listesini belirle.
2. **Doğal Yaz (`DRAFT`):** İlgili dilin referans dosyasına (`en-anti-slop.md` veya `tr-anti-slop.md`) göre sıfırdan insan eliyle yazılmış gibi kurgula.
3. **Otomatik Denetle (`LINT`):** Yazdığın metni mutlaka yerel denetleyiciden geçir (`store-research` global kurulu değilse `pip install "git+https://github.com/koraybaysoy/appstore-playstore-research.git"` ile kurulabilir):
   ```powershell
   # Repo içinde:
   .\.venv\Scripts\python.exe -m store_research.cli lint-copy --lang tr --field gp_description --keywords "kelime1,kelime2,kelime3" --file "<taslak.txt>"
   # Global kurulumda (başka projelerden):
   store-research lint-copy --lang tr --field gp_description --keywords "kelime1,kelime2,kelime3" --file "<taslak.txt>"
   ```
4. **Düzelt & Onayla (`VERIFY`):** `lint-copy` çıktısında herhangi bir em-dash, AI klişesi, eksik kilitli anahtar kelime, hitap tutarsızlığı veya limit aşımı varsa metni düzeltip tekrar denetle; yalnızca **PASS** aldığında teslim et.
