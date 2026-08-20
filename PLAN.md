# Kişisel Finans Yönetim Paneli — Proje Planı

Bu dosya projenin tek referans noktasıdır. Her Claude Code oturumu bu dosyayı okur.
Karar değiştiğinde bu dosya güncellenir. `CLAUDE.md` çalışma kurallarını tanımlar, bu dosya **ne yapılacağını** tanımlar.

---

## Genel Bakış

- **Proje:** Kişisel Finans Yönetim Paneli — Türkiye'ye özgü kişisel finans SaaS'ı
- **Sahibi:** Yaren Nisa Alkan (RTEÜ Bilgisayar Mühendisliği)
- **Süre:** 15 gün (dolu dolu)
- **Teslim:** 15. günün sonunda deploy edilmiş, çalışan uygulama
- **Amaç:** Portföy projesi; teslim gerekliliği nedeniyle Vue kullanılıyor
- **15 gün sonrası:** Faz 3/4/5 planı hazır (bu dosyanın altında). React'a çevirme dahil kararlar 15 gün sonra alınacak.

---

## Stack (Kilit)

### Backend
- Python 3.11+
- FastAPI (REST API)
- SQLAlchemy 2.x (ORM)
- SQLite (veritabanı — production'da PostgreSQL'e taşınacak, Faz 5)
- Alembic (migration)
- python-jose (JWT)
- APScheduler (in-process cron)
- httpx (async HTTP client — dış API çağrıları için)
- Pydantic v2 (veri doğrulama)

### Frontend
- Vue 3 (Composition API + `<script setup>`)
- TypeScript (strict mode)
- Vite (build tool)
- Tailwind CSS
- shadcn-vue / radix-vue (UI component library)
- Pinia (state management)
- Vue Router
- vue-echarts (grafikler)
- VeeValidate + Zod (form validation)

### Deploy
- Backend: Render (ücretsiz tier)
- Frontend: Vercel (ücretsiz tier)

### Yerel Geliştirme
- Klasör: Masaüstünde `finans-paneli/`
- Git: Yerel `git init`, GitHub'a push zorunlu değil
- Node 20+ ve Python 3.11+ gerekli

---

## Ana Kararlar ve Gerekçeler

1. **ML kategori tespiti yok, kural tablosu var.** `services/categorization.py` içinde `~200 satır dict` — "migros/carrefour/bim → Market" gibi. Portföyde "kural motoru yazdım" demek yarım ML'den iyidir.

2. **Auth: JWT + refresh rotation + "beni hatırla" yeterli.** Password reset (SMTP) yok — 15 günlük scope'ta gereksiz karmaşıklık. Faz 3'te eklenir.

3. **Aylık kapanış modalı dahil.** Küçük feature ama mülakat anlatısı için değerli.

4. **Renk paleti kararı:** Accent violet (`--accent: #7C3AED`), light/dark tema, kategori renkleri sabit. Tam referans: `docs/design-tokens.md`. CSS variables ile yönetilir (`--bg-primary`, `--cat-market`, vb.), hardcoded renk yasak.

5. **Business logic framework-bağımsız katmanda.** Tüm hesaplar, dönüştürmeler, taksit matematiği `frontend/src/lib/business/` altında saf TypeScript olarak durur. Vue component'lerinden çağrılır. İleride React'a geçilirse bu katman aynen taşınır.

6. **15 gün + Vue tercihi = scope sertçe kesildi.** Aşağıdaki özellikler bu 15 günde YOKTUR ve Faz 3/4/5'e alınmıştır: SHAP, LSTM, Prophet, Isolation Forest, ses girişi, offline-first, IndexedDB, ML kategori, ortak bütçe, fiş/makbuz upload, alt kategori sistemi, gamification.
   - ✅ **Karar (2026-08-20): Renkli kategori takvimi listeden çıkarıldı, kapsama alındı.** Kullanıcı bilinçli olarak erteleme kararını değiştirdi — bkz. `docs/design-tokens.md`'deki "kategori tutarlılığı" ilkesi zaten bunu öngörüyordu.

---

## Klasör Yapısı

```
finans-paneli/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── models/           # SQLAlchemy modelleri
│   │   ├── schemas/          # Pydantic şemaları
│   │   ├── routers/          # FastAPI route'ları
│   │   ├── services/         # İş logic'i
│   │   │   ├── categorization.py
│   │   │   ├── recurring.py
│   │   │   ├── csv_import/
│   │   │   └── external_apis/  # TCMB, goldapi, CoinGecko
│   │   ├── auth/
│   │   └── jobs/             # APScheduler task'ları
│   ├── alembic/              # Migration'lar
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── main.ts
│   │   ├── App.vue
│   │   ├── router/
│   │   ├── stores/           # Pinia
│   │   ├── views/            # Sayfa component'leri
│   │   ├── components/       # UI component'leri
│   │   ├── lib/              # ÇERÇEVE BAĞIMSIZ katman (React'a taşınır)
│   │   │   ├── api/          # API client
│   │   │   ├── types/        # TS tip tanımları
│   │   │   ├── schemas/      # Zod şemaları
│   │   │   ├── business/     # Hesaplamalar, dönüşümler
│   │   │   └── utils/
│   │   ├── assets/
│   │   └── styles/           # Tailwind config, CSS variables
│   ├── public/
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── package.json
├── docs/
│   └── design-tokens.md      # Renk paleti + Tailwind config referansı
├── PLAN.md                   # Bu dosya
├── CLAUDE.md                 # Claude Code kuralları
├── PROGRESS.md               # Günlük ilerleme kaydı
└── README.md                 # Portföy tanıtımı
```

---

## Sayfa & Navigasyon Yapısı

Sidebar gruplu ve collapsible (daraltıldığında yalnızca ikonlar). Gruplar ince çizgiyle ayrılır.

- **Para Yönetimi:** Gelirler · Giderler · Hesaplar · Kartlar
- **Planlama:** Hedefler · Bütçe · Abonelikler
- **Analiz:** Yatırımlar · Raporlar
- **Sistem:** Bildirimler · Profil · Ayarlar

Ayrıca en üstte Dashboard (grupsuz), en altta kullanıcı avatarı + isim + dropdown.

**Gelirler / Giderler / İşlemler ayrımı:**
- **Gelirler:** gelir grafiği (aylık trend) + tekrarlayan gelir formu + gelir listesi
- **Giderler:** gider grafiği + kategori dağılımı (pie) + toplu seçim / satır içi düzenleme / arama
- **İşlemler:** tüm hareketleri (gelir + gider + transfer) listeler; tür / kategori / tarih filtresi. Transfer buradan görüntülenir ama **Hesaplar** sayfasından başlatılır.

---

## Faz 1 — Çalışan MVP (Gün 1–12)

### Gün 1 · Setup

- Frontend ve backend iskeleti
- TypeScript config, Tailwind + shadcn-vue kurulumu
- Renk paleti CSS variables entegrasyonu (light + dark) — kaynak `docs/design-tokens.md`
- Sidebar layout + Vue Router routing yapısı
- Pinia store iskeleti
- SQLite bağlantısı + ilk Alembic migration
- Backend: `GET /health` endpoint
- Frontend: sidebar + boş dashboard placeholder

### Gün 2 · Auth

- User model + Pydantic şemaları
- Register/login endpoints
- JWT access token + refresh token rotation
- Protected route middleware
- "Beni hatırla" checkbox (refresh token süresi uzun)
- Frontend auth store (Pinia)
- Login sayfası

### Gün 3–4 · Hesaplar + Gelir/Gider

- Account model + CRUD
- Hesaplar arası transfer endpoint'i
- Category tablosu (predefined + kullanıcı tanımlı)
- Transaction model (income/expense unified)
- Recurring transaction sistemi (frequency + next_due_date)
- APScheduler daily cron: due olan recurring'leri otomatik ekler
- Kural tabanlı auto-categorization (`services/categorization.py`)
- **Küçük özellikler dahil:** toplu seçim, satır içi düzenleme, arama, tarih aralığı seçici
- **Veri modelleme kararı (birlikte):** Transfer = 2 Transaction row (from + to) mı, ayrı Transfer tablosu mu?

### Gün 5–6 · Kartlar + Taksit

- Card model (isim, limit, ekstre kesim günü, son ödeme günü)
- Kart harcaması = Transaction (`card_id` dolu, `account_id` boş). Taksitli ise parent+child (yukarıdaki karara bak), tek çekimse tek satır.
- Kart ödemesi: bir hesaptan gider Transaction'ı + kartın borcunu azaltan CardPayment kaydı — ikisi birlikte tek endpoint'te oluşturulur
- Kart güncel borcu = SUM(kart Transaction'ları, parent hariç) − SUM(CardPayment)
- Kullanılabilir limit = credit_limit − güncel borç
- Ekstre kesim tarihi vs son ödeme tarihi ayrımı (statement_day / due_day, işlemin hangi ekstreye düştüğünü hesaplayan fonksiyon)
- Kart bazlı harcama listesi
- Taksit takvimi (hangi ay ne kadar ödeme çıkar — child transaction'ların tarihine göre gruplama)
- Kart bazlı kategori dağılım grafiği (vue-echarts pie)
- **Veri modelleme kararı (birlikte):** Parent transaction + child installments mı, single transaction + schedule table mı? → ✅ Karar aşağıda

### Gün 7 · Bütçe + Finansal Hedefler

**Bütçe:**
- Category budget model
- Progress hesabı
- Rollover seçeneği (bu ay artan gelecek aya)
- Aşım state (yeşil/sarı/kırmızı)
- Bütçe vs gerçek harcama karşılaştırma grafiği (vue-echarts bar)

**Finansal Hedefler modülü:**
- Goal model (hedef adı, hedef tutar, mevcut birikim, opsiyonel bağlı hesap)
- İlerleme progress bar (yüzde + kalan tutar)
- Tahmini bitiş tarihi (aylık ortalama birikim hızından hesaplanır)
- Hedefe para ekleme/çıkarma (birikim hesabıyla ilişkilendirilebilir)
- Örnek: "Tatil fonu — 20.000 ₺ / 50.000 ₺, tahmini bitiş Mart 2027"

### Gün 8 · Abonelikler

- Subscription model
- Yenileme tarihinde otomatik expense yaratma (cron)
- Yıllık toplam maliyet hesabı
- Deneme sonu takibi ("14 gün sonra ücretli olacak")
- Bütçeye otomatik yansıma

### Gün 9–10 · Yatırım + Dış API'ler

- TCMB XML feed wrapper (günlük cron + cache)
- goldapi.io wrapper
- CoinGecko wrapper
- Investment model (alım geçmişi + ortalama maliyet)
- Gerçekleşen vs kağıt üstü kar/zarar
- Varlık dağılım grafiği (vue-echarts pie)
- Rate limiting + fallback (API çökerse cached değer kullanılır)

### Gün 11–12 · Dashboard + Raporlar + Profil + Bildirimler

> Yoğun bir gün; Profil/Bildirimler gerekirse Gün 12 sabahına taşabilir. Faz 2'nin özel feature'ları (Gün 12–15) kendi günlerinde sabit kalır.

**Dashboard + Raporlar:**
- KPI kartları (toplam bakiye, ay gelir/gider, tasarruf oranı, delta göstergesi)
- Kural tabanlı Finansal Sağlık Skoru (5 metriğin ağırlıklı ortalaması, 0-100)
- Dashboard grafikleri: Gelir-Gider bar + Kategori pie
- Yaklaşan ödemeler feed
- Raporlar sayfası: aylık karşılaştırma, kategori dağılımı, 12 ay trend (line)

**Profil sayfası:**
- Ad, email görüntüleme/düzenleme
- Para birimi tercihi (varsayılan TRY)
- Şifre değiştirme (mevcut şifre + yeni şifre)
- Sidebar altında avatar + isim + dropdown (Profil / Ayarlar / Çıkış)

**Bildirimler sayfası:**
- Notification model (tip, başlık, mesaj, okundu, tarih)
- Liste görünümü, okundu/okunmadı badge
- Bildirim kaynakları: bütçe aşımı, yaklaşan ödeme, deneme sonu, hedef tamamlandı
- Sidebar'da okunmamış sayısı badge'i

**Faz 1 sonu:** Uygulama uçtan uca çalışıyor. Deploy edilebilir durumda.

---

## Faz 2 — Farklılaştırıcılar + Deploy (Gün 13–16)

> Not: Gün numaraları Faz 1'de Gün 11-12'nin (Dashboard+Raporlar+Profil+Bildirimler)
> tek oturumda birleşmesi nedeniyle bir kaydı — orijinal "Gün 12/13/14/15" burada
> "Gün 13/14/15/16" oldu. Toplam gün sayısı 15'ten 16'ya çıktı (2026-08-16'da
> kullanıcıyla konuşulup onaylandı).

### Gün 13 · "Pahalıya mı Çıkacak?" Simülatörü

- Bileşik faiz + enflasyon düzeltmesi matematiği (`lib/business/simulator.ts`)
- Slider-based interaktif UI
- Senaryo karşılaştırma çizgi grafiği (altın / fon / mevduat / borç kapama)
- Sabit varsayımlar: yıllık altın getirisi, mevduat faizi, TÜFE ortalaması
- **Portföyün öne çıkan özelliği burası**

### Gün 14 · CSV Import + TÜFE

- Garanti + İş Bankası CSV parser'ları (`services/csv_import/`)
- Preview → confirm akışı
- Import sırasında auto-categorization
- TCMB EVDS API entegrasyonu (TÜFE)
- Raporlarda "reel vs nominal" toggle ("Geçen yıl 10.000 ₺, bu yıl 14.000 ₺ — reel olarak aynı")

### Gün 15 · Aylık Kapanış + Ayarlar + Polish

- Ay bitiminde tetiklenen modal ("Bu ay Xk harcadın, bütçenin %Y'si. Şu 3 kategoride sınırı aştın. Gelecek ay güncellemek ister misin?")

**Ayarlar sayfası:**
- Dark mode toggle (tema tercihi kalıcı)
- CSV export (işlemleri dışa aktar)
- Veri silme (tüm işlemleri / hesabı sıfırlama, onay modalı ile)

**Polish:**
- Her modül için boş durum tasarımı
- Skeleton loading state'leri
- Toast notification'lar
- Demo modu (seed data script)
- Responsive kontrol

### Gün 16 · Deploy + Sunum + Roadmap

- Backend → Render deploy
- Frontend → Vercel deploy
- Environment variables + CORS ayarı
- README (screenshotlar + mimari diyagramı + kurulum + Yol Haritası bölümü)
- 2 dakikalık demo video (Loom)
- Kritik path testleri (transfer, taksit hesabı, bütçe aşımı)
- GitHub'a push + GitHub Issues + Milestones kurulumu (Faz 3/4/5 hepsi buraya)

---

## Yol Boyu Çözülecek Veri Modelleme Kararları

Bu kararlar geldiği günde birlikte konuşulacak:

1. **Transfer modeli (Gün 3-4):** İki yaklaşımdan hangisi?
   - A) 2 Transaction row (kaynak hesaptan expense, hedef hesaba income), aralarında `transfer_group_id`
   - B) Ayrı Transfer tablosu (from_account, to_account, amount)
   - ✅ **KARAR (2026-08-10): A seçildi.** Transfer = kaynak hesapta expense + hedef hesapta income, ortak `transfer_group_id` (UUID) ile bağlanır. Her şey tek Transaction tablosunda → bakiye/liste sorguları basit. Gelir-gider raporlarında `transfer_group_id IS NOT NULL` olanlar hariç tutulur (transfer gerçek gelir/gider değil).

2. **Taksit modeli (Gün 5-6):** İki yaklaşımdan hangisi?
   - A) Parent transaction + N child installment record
   - B) Single transaction + ayrı `installment_schedule` tablosu
   - ✅ **KARAR (2026-08-11): A seçildi.** 1 parent Transaction (toplam tutar, sadece görüntüleme amaçlı, aggregate'lerden hariç tutulur) + N child Transaction (`installment_parent_id` ile parent'a bağlı, her biri kendi tarihi/tutarıyla gerçek bir harcama satırı). Child'lar zaten Transaction olduğu için mevcut filtre/kategori/rapor altyapısı (Gelirler/Giderler/İşlemler) hiçbir ek kod olmadan taksitleri de kapsar. Transaction'a `card_id`, `installment_parent_id`, `installment_no`, `installment_count` kolonları eklenir; `account_id` nullable olur (kart harcaması bir hesabı değil kartı etkiler — kartın borcu, ödeme yapılınca hesaptan düşer).

3. **Bakiye hesabı (Gün 3-4):** İki yaklaşımdan hangisi?
   - A) Account.balance kolonu, her transaction'da güncelleniyor
   - B) Her istekte transaction'lardan hesaplanıyor (event sourcing benzeri)
   - ✅ **KARAR (2026-08-10): B seçildi.** Account tablosunda `balance` kolonu YOK. Bakiye = o hesabın transaction'larının `SUM(income) - SUM(expense)` ile anlık hesaplanır (opsiyonel `starting_balance` başlangıç bakiyesi eklenir). Bakiye her zaman doğru, tutarsızlık imkansız. Bu ölçekte performans sorunu yok.

4. **Finansal Hedef ilerlemesi (Gün 7):** İki yaklaşımdan hangisi?
   - A) Bağımsız sayı — Goal'un kendi `current_amount` kolonu, "para ekle/çıkar" ile manuel güncellenir, hiçbir hesabı etkilemez
   - B) Hesaba bağlı (otomatik) — ilerleme = bağlı Birikim hesabının güncel bakiyesi, "para ekle" gerçek bir Transaction yaratır
   - ✅ **KARAR (2026-08-14): A seçildi.** Goal kendi `current_amount` kolonunu tutar, "para ekle/çıkar" sadece bu sayıyı değiştirir (GoalContribution kayıtları ile — tarih bazlı geçmiş, tahmini bitiş tarihi hesaplamak için gerekli). Hiçbir Account/Transaction etkilenmez. Basit, hesaplarla karışmaz; opsiyonel `linked_account_id` sadece görüntüleme amaçlı ("bu hedef Birikim hesabımla ilişkili" notu), bakiyeyi otomatik yansıtmaz.

5. **Abonelik modeli (Gün 8):** İki yaklaşımdan hangisi?
   - A) Ayrı Subscription tablosu (kendi cron'u)
   - B) RecurringTransaction'ı `is_subscription`/`trial_end_date` kolonlarıyla genişlet
   - ✅ **KARAR (2026-08-15): A seçildi.** Subscription kendi tablosu: isim, tutar, billing_cycle (monthly/yearly), next_billing_date, trial_end_date (opsiyonel), account_id/card_id (tam biri dolu), category_id, is_active. Kendi cron'u RecurringTransaction'ın tarih ilerletme yardımcılarını (`date_utils.add_months`) paylaşır ama ayrı çalışır. "Yıllık toplam maliyet" ve "deneme sonu 14 gün kaldı" gibi abonelik'e özgü hesaplamalar genel amaçlı RecurringTransaction tablosunu kirletmeden temiz kalır.

6. **goldapi.io API key (Gün 9-10):** Kullanıcının key'i yok mu?
   - ✅ **KARAR (2026-08-15): Mock veri ile ilerle.** `services/external_apis/gold.py`, `settings.goldapi_key` doluysa gerçek API'ye, boşsa sabit mock değere (`Decimal("2450.00")` gram altın TL) düşer. `.env.example`'da `GOLDAPI_KEY=` boş hazır durur — key eklenince kod değişmeden gerçeğe geçer. TCMB (döviz) ve CoinGecko (kripto) gerçek API — ikisi de key istemiyor.

7. **Investment modeli (Gün 9-10):** İki yaklaşımdan hangisi?
   - A) Alım/satım geçmişi (Investment + InvestmentTransaction, ağırlıklı ortalama maliyet hesaplardan türetilir)
   - B) Basit özet (Investment.quantity + avg_cost, manuel güncellenir, geçmiş yok)
   - ✅ **KARAR (2026-08-15): A seçildi.** Investment (asset_type) + InvestmentTransaction (type: buy/sell, quantity, price_per_unit, date) — Account bakiyesi/Goal kararlarıyla tutarlı "kayıtlardan hesapla" yaklaşımı. Ağırlıklı ortalama maliyet = SUM(buy.qty×price)/SUM(buy.qty). Satış anındaki gerçekleşen kâr/zarar = (satış fiyatı − o anki ort. maliyet) × miktar — bu hesap B ile mümkün değildi, PLAN'daki "gerçekleşen vs kağıt üstü kâr/zarar" maddesi A'yı gerektiriyordu.

Her karar için trade-off'lar birlikte tartışılacak, sonra `PLAN.md`'ye eklenecek.

---

## Yol Haritası (15 Gün Sonrası)

### Faz 3 — Ürünü Zenginleştir (post-launch, ML gerektirmez)

- Alışkanlık Heatmap görünümü (GitHub contribution graph tarzı) — 2-3 gün
- Ortak Bütçe modülü (çift/ev arkadaşı) — 4-5 gün
- Fiş/makbuz upload — 2 gün
- Alt kategori sistemi — 1 gün
- Basit gamification (streak + rozet) — 1-2 gün

### Faz 4 — AI/ML Derinleştirme (her biri mini proje)

- ML tabanlı kategori tespiti (embedding + kNN + online learning)
- Zaman serisi anomali tespiti (SARIMA/Prophet + Isolation Forest)
- XAI destekli finansal uyarılar (SHAP) — önce trained cash-flow risk model
- LSTM bütçe tahmini
- Ses ile işlem girişi (Web Speech API + NLP)

### Faz 5 — Production-Grade Altyapı

- SQLite → PostgreSQL migration
- Celery + Redis (uzun süren job'lar)
- Offline-first (IndexedDB + service worker + Workbox)
- AES-256 field-level encryption (IBAN, kart limiti)
- Rate limiting + Sentry + structured logging

### Ayrıca gelecekteki karar

- **React port:** 15 gün sonrası değerlendirilecek. Business logic `src/lib/` altında framework-bağımsız durduğu için port işi ~5-7 gün. Ama Vue ile devam etmek de opsiyon.

---

## Portföy Vitrini

Gün 15'te README + demo video hazırlanırken şu 3 özelliği öne çıkarıyoruz:

1. **Taksit sistemi** — Türkiye'ye özgü, hiçbir yabancı finans uygulaması doğru yapmıyor
2. **"Pahalıya mı Çıkacak?" simülatörü** — piyasada nadir, interaktif, matematiksel
3. **CSV import (2 banka)** — gerçek engineering problemi, banka formatları normalize edildi

Ek olarak:
- TÜFE enflasyon düzeltmesi ("reel vs nominal") — sadece Türkiye'de anlam kazanır
- Finansal Sağlık Skoru — kural tabanlı ama etkileyici widget
