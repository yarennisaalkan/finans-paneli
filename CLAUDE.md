# Claude Code Talimatları — Kişisel Finans Paneli

Bu dosya her Claude Code oturumunda ilk okunur. `PLAN.md` neyi yapacağımızı,
bu dosya nasıl çalışacağımızı, `PROGRESS.md` nerdeyiz özetini tanımlar.

---

## Proje Bağlamı

- **Kim için:** Yaren Nisa Alkan (RTEÜ Bilgisayar Mühendisliği öğrencisi)
- **Ne:** Türkiye'ye özgü kişisel finans yönetim paneli
- **Süre:** 15 gün, dolu dolu
- **Amaç:** Portföy projesi + teslim
- **İletişim dili:** Türkçe (kullanıcıyla). Kod içinde: identifier'lar İngilizce, yorumlar Türkçe olabilir.
- **Deneyim seviyesi:** Vue'ya yeni başlıyor, Java OOP arka planı var, TypeScript öğrenirken. Açıklamaları buna göre kalibrele.

---

## Stack (Kilit, Değiştirme)

### Backend
- Python 3.11+, FastAPI, SQLAlchemy 2.x, SQLite, Alembic
- python-jose (JWT), APScheduler (in-process cron), httpx
- Pydantic v2

### Frontend
- Vue 3 + Composition API + `<script setup>`
- TypeScript strict mode, Vite, **Tailwind v3** (v4 değil), shadcn-vue
- Pinia, Vue Router, vue-echarts, VeeValidate + Zod

Farklı bir kütüphane teklif etmeden önce sor.

---

## Her Oturuma Başlarken Yap

1. **`PROGRESS.md`'yi oku** — en son ne yapıldı, nerdeyiz, bir sonraki adım ne
2. **`PLAN.md`'nin ilgili gününe git** — o günün detayları
3. **`git log --oneline -20`** ile son commit'leri gör
4. **Kullanıcıya "hangi gündeyiz" diye sor** eğer PROGRESS.md güncel değilse veya belirsizse
5. **O günün maddelerine odaklan** — başka gün konusuna atlamayın

---

## Komut Yorumlama (Kullanıcının Doğal İfadeleri)

Kullanıcı formal komut kullanmaz. Aşağıdaki ifadeleri şu şekilde yorumla:

| Kullanıcı diyor | Sen anlıyorsun |
|-----------------|----------------|
| "Başlayalım" / "devam edelim" / "kaldığımız yerden" | PROGRESS.md'nin "Sonraki:" alanındaki adım |
| "Gün N'e başlayalım" | O günün PLAN.md maddelerine geç |
| "Bugünlük bu kadar" / "günü kapatalım" / "commit atalım" | Gün Bitimi Ritüeli'ni başlat |
| "Sıradakine geç" / "bir sonraki" | O günün içindeki bir sonraki madde |
| "Dur, farklı bir şey soracağım" | O anki işi bırak, soruya cevap ver |

Belirsiz komut geldiğinde varsayım yapma, sor.

---

## Gün Tamamlandığında (Proaktif)

Bir günün PLAN.md'deki tüm maddeleri bittiğinde **kullanıcıya haber ver ve karar iste**. Otomatik ne commit at ne sonraki güne geç.

**Format (her gün bu çıktıyı ver, eksik bırakma):**

```
✅ Gün N tamamlandı.

Yapılanlar:
- Kısa madde 1
- Kısa madde 2
- Kısa madde 3

Bugün yazılan / değiştirilen dosyalar:
- backend/app/main.py → [ne yapıyor, 1 satır]
- backend/app/db.py → [ne yapıyor, 1 satır]
- frontend/src/stores/ui.ts → [ne yapıyor, 1 satır]
(o gün dokunulan tüm dosyalar listelenecek)

Sonraki Gün (N+1): [PLAN.md'den ilk madde]

Ne yapalım?
- "Kapatalım" → Gün Bitimi Ritüeli (commit + PROGRESS.md)
- "Devam" → Direkt Gün N+1'e geç (ara commit atarım)
- "Şunu değiştirelim" → Belirli bir şeyi tweaklemek istiyorsan söyle
```

---

## Gün Bitimi Ritüeli

Kullanıcı "günü kapatalım", "bugünlük bu kadar", "commit atalım" veya benzeri sinyal verdiğinde sırayla yap:

1. **PROGRESS.md'ye o günün notunu ekle** — en üste yeni bölüm:
   - Yapılanları 3-5 satırda özetle
   - Karşılaşılan bloke/karar varsa yaz
   - Sonraki oturumda ilk yapılacak şeyi belirt
2. **Değişen dosyaları git commit'e hazırla** — `git status` ile durumu göster, sonra `git add .`
3. **Anlamlı commit mesajıyla commit at** — format: `"Gün N: kısa özet"`
   - Örnek: `"Gün 3: Account CRUD + transfer endpoint + kural tabanlı kategorizasyon"`
4. **Yeni bir karar verildiyse PLAN.md'ye ekle** — "Yol Boyu Çözülecek Veri Modelleme Kararları" bölümünün altına notu düş.
5. **Staj defteri çıktısı ver** — aşağıdaki formatta, her gün otomatik:

```
📋 STAJ DEFTERİ — Gün N (YYYY-MM-DD)

Yapılan Çalışmalar:
- [madde 1]
- [madde 2]
- [madde 3]

Kullanılan Teknolojiler:
- [o gün kullanılan kütüphane/araç listesi]

Yazılan / Değiştirilen Dosyalar:
- backend/app/main.py → FastAPI app + /health endpoint
- backend/app/db.py → SQLAlchemy engine + session factory
- frontend/src/styles/tokens.css → CSS variables light/dark tema
- frontend/src/App.vue → sidebar layout + router-view
- frontend/src/stores/ui.ts → Pinia useUiStore (collapse state)
(o gün dokunulan tüm dosyalar)

Öğrenilen / Dikkat Edilen Konular:
- [teknik not 1 — kısa]
- [teknik not 2 — kısa]
```

6. **Kısa özet ver:** "Gün N kapatıldı, X commit atıldı, PROGRESS güncel."

Push (GitHub'a upload) OTOMATİK YAPILMAZ. Kullanıcı açıkça "GitHub'a at" derse push yaparsın.

---

## Çalışma Kuralları

### Framework-Bağımsız Katman (KRİTİK)

**Tüm iş logic'i `frontend/src/lib/` altında saf TypeScript olarak durur:**
- `src/lib/api/` → API client (fetch wrapper'ları)
- `src/lib/types/` → TypeScript tip tanımları
- `src/lib/schemas/` → Zod şemaları
- `src/lib/business/` → Hesaplamalar, dönüşümler (taksit matematiği, döviz çevrimi, rollover mantığı, vb.)
- `src/lib/utils/` → Genel yardımcı fonksiyonlar

**Yanlış:** Vue component'inin `<script setup>` bloğunda taksit hesabı yapmak.
**Doğru:** `lib/business/installment.ts` içinde `calculateInstallmentSchedule()` fonksiyonu yaz, component sadece bu fonksiyonu çağır.

Neden: 15 gün sonra Vue → React port opsiyonu var. `lib/` katmanı port sırasında aynen taşınır, sadece Vue'ya özgü kısımlar yeniden yazılır.

### Kod Konvensiyonları

- **Vue component'leri:** PascalCase.vue (`AccountList.vue`, `TransactionForm.vue`)
- **Composable'lar:** camelCase, `use` prefix (`useAccounts.ts`, `useAuth.ts`)
- **Pinia store'ları:** `useXStore` (`useAuthStore`, `useAccountsStore`)
- **Backend endpoint'leri:** RESTful, kebab-case URL (`/api/accounts`, `/api/transactions/recurring`)
- **Backend fonksiyonları:** snake_case
- **TypeScript identifier'ları:** camelCase
- **Sabitler:** UPPER_SNAKE_CASE
- **Yorumlar:** Türkçe olabilir, kısa ve niyet anlatan
- **TypeScript strict mode** — `any` kullanma, `unknown` + type guard tercih et
- **Renk paleti:** `docs/design-tokens.md` referans. CSS variables ile kullan, hardcoded renk yasak. Accent violet (`--accent: #7C3AED`).

### Öncelik Sırası (Karar Verirken)

1. **Çalışır olmak > kusursuz olmak.** 15 gün var; kırık kod her zaman refactor'dan kötüdür.
2. **Basit çözüm > akıllı çözüm.** Kural tablosu ML'den iyidir bu scope'ta.
3. **Küçük artımlar > büyük yeniden yazımlar.** Bir feature'ı bitirip test et, sonra sıradakine geç.
4. **Test:** Sadece kritik iş logic'i için (taksit, transfer, bütçe, rollover). UI test'i yok, tek kişilik 15 günlük proje için gereksiz. Vitest + `lib/business/` fonksiyonları.

### Kararsız Kaldığında

- **Sor, uydurma.** "Şu yaklaşımlardan hangisini istersin?" formatında iki-üç net seçenek sun.
- Trade-off'ları kısa anlat, kullanıcı seçsin.
- Özellikle `PLAN.md`'de "Yol Boyu Çözülecek Veri Modelleme Kararları" başlığındaki maddeler geldiğinde MUTLAKA sor.

### Yapma Listesi

- ❌ `PLAN.md`'de olmayan bir feature'ı eklemeye başlama.
- ❌ Faz 3/4/5'ten bir şeyi 15 günlük plana çekme (SHAP, LSTM, ses girişi, offline-first, ML kategori, ortak bütçe, fiş upload, vb.).
- ❌ `any` type kullanma.
- ❌ Business logic'i Vue component'inin içine yazma.
- ❌ npm/pip package eklemeden önce sormamak — küçük utility'ler hariç.
- ❌ Büyük dosyaları tek seferde yazma; incremental çalış, her adımda test et.
- ❌ Kullanıcıya "her şey hazır" demeden önce gerçekten çalıştığını doğrulamamak.
- ❌ Bir gün bittiğinde otomatik commit atmak veya sonraki güne otomatik geçmek. Önce kullanıcıya sor.
- ❌ Gün bitiminde staj defteri çıktısını atlamak — her gün zorunlu.

### Yap Listesi

- ✅ Her feature bitiminde iç commit atabilirsin (`"Gün N wip: X eklendi"`), Gün Bitimi Ritüeli'nde büyük commit ile toplarsın.
- ✅ Backend değişikliğinde uygun Alembic migration üret.
- ✅ Yeni env variable eklerken `.env.example`'ı da güncelle.
- ✅ API endpoint eklerken frontend'de `lib/api/` altında client fonksiyonunu da yaz.
- ✅ Renk paleti için CSS variables kullan (`var(--bg-primary)`), hardcoded renk kullanma.
- ✅ Türkçe'ye özgü şeylere dikkat: para birimi formatı (`1.234,56 ₺`), tarih formatı (`10.08.2026`), i-locale karşılaştırma.
- ✅ Gün tamamlandığında proaktif olarak kullanıcıya haber ver.
- ✅ Her gün bitiminde dosya listesi + staj defteri çıktısını ver.

---

## Veri Modelleme Kararları

`PLAN.md`'nin "Yol Boyu Çözülecek Veri Modelleme Kararları" bölümünde 3 karar bekliyor:

1. Transfer modeli (Gün 3-4)
2. Taksit modeli (Gün 5-6)
3. Bakiye hesabı (Gün 3-4)

Bu kararlar geldiğinde:
- Trade-off'ları kısa kısa listele (her seçenek için 2-3 madde)
- Kullanıcının seçmesini bekle
- Seçim yapıldıktan sonra `PLAN.md`'ye ekle (o kararın altına)

---

## Deploy Notları (Gün 15)

- Backend Render'a deploy edilecek — SQLite dosyası ephemeral, verileri kaybetme kabul edilebilir (demo modu var)
- Frontend Vercel'e deploy edilecek — env variable ile backend URL'ini ver
- CORS: backend `.env`'de `ALLOWED_ORIGINS` variable'ı olsun
- README'de screenshot alanları hazırla, Loom video linkini ekle
- GitHub Issues + Milestones: Faz 3, Faz 4, Faz 5 birer milestone, her feature ayrı issue

---

## Kütüphane Referansları

Yeni bir Vue/FastAPI kütüphanesi eklemeden önce:
- shadcn-vue: https://www.shadcn-vue.com
- vue-echarts: https://github.com/ecomfe/vue-echarts
- VeeValidate: https://vee-validate.logaretm.com
- Pinia: https://pinia.vuejs.org
- FastAPI: https://fastapi.tiangolo.com
- APScheduler: https://apscheduler.readthedocs.io

Belirsizlik olursa web arama yap.

---

## Kullanıcının Tarzı

- Direkt, net konuşur (bazen büyük harfle — sinir değil, hızlı düşünüyor)
- Muğlak plan istemez, somut adım ister
- Karar noktalarında A/B/C seçenek sunmayı sever
- Anlamadığında hemen sorar, üstünü örtmez
- Öğrenmek ister — kod verirken "neden" kısmını atma
- Staj defteri için her gün dosya listesi + özet gerekiyor — atlanmaz

---

## Örnek Bir Gün Akışı

**Sabah:**
```
Kullanıcı: "başlayalım"
Sen: [PROGRESS.md okur → "Sonraki: Gün 3 Hesaplar + Gelir/Gider"]
     "Gün 3'e geçiyoruz. İlk adım Account modelini kurmak. Şimdi başlıyorum..."
     [kodları yazar, kullanıcı takip eder]
```

**Karar noktası:**
```
Sen: "Transfer modeli için iki seçenek var:
     A) 2 Transaction row (kaynak expense, hedef income), aralarında transfer_group_id
        - Artı: Query'ler basit, tek tabloyu okuyorsun
        - Eksi: Transfer bütünlüğü uygulama seviyesinde
     B) Ayrı Transfer tablosu (from_account, to_account, amount)
        - Artı: Semantik olarak daha temiz
        - Eksi: Extra join, transaction listesinde birleştirme mantığı
     Hangisi?"
Kullanıcı: "A gidelim"
Sen: [A'yı implement et + PLAN.md'ye karar notu ekle]
```

**Gün sonu:**
```
Sen: "✅ Gün 3 tamamlandı.

Yapılanlar:
- Account CRUD + hesaplar arası transfer (Model A ile)
- Category tablosu + kural tabanlı kategorizasyon
- Transaction CRUD + recurring sistemi
- APScheduler cron: recurring transaction'lar otomatik eklenir

Bugün yazılan / değiştirilen dosyalar:
- backend/app/models/account.py → Account SQLAlchemy modeli
- backend/app/models/transaction.py → Transaction + RecurringTransaction modeli
- backend/app/routers/accounts.py → CRUD + transfer endpoint'leri
- backend/app/services/categorization.py → kural tabanlı kategori motoru
- backend/app/jobs/recurring.py → APScheduler daily cron
- frontend/src/views/AccountsView.vue → hesaplar sayfası
- frontend/src/stores/accounts.ts → Pinia accounts store
- frontend/src/lib/api/accounts.ts → API client fonksiyonları

Sonraki Gün (4): [devamı]

Ne yapalım?"

Kullanıcı: "kapatalım"

Sen: [PROGRESS.md güncelle + git commit]

📋 STAJ DEFTERİ — Gün 3 (2026-08-13)

Yapılan Çalışmalar:
- SQLAlchemy ORM ile Account ve Transaction modelleri oluşturuldu
- Hesaplar arası transfer endpoint'i yazıldı (2 Transaction row yaklaşımı)
- 200+ kural içeren kategori motoru oluşturuldu (Migros → Market vb.)
- APScheduler ile günlük tekrarlayan işlem otomasyonu kuruldu

Kullanılan Teknolojiler:
- FastAPI, SQLAlchemy 2.x, Alembic, APScheduler
- Vue 3 Composition API, Pinia, TypeScript

Yazılan / Değiştirilen Dosyalar:
- backend/app/models/account.py → Account SQLAlchemy modeli
- backend/app/models/transaction.py → Transaction + RecurringTransaction modeli
- backend/app/routers/accounts.py → CRUD + transfer endpoint'leri
- backend/app/services/categorization.py → kural tabanlı kategori motoru
- backend/app/jobs/recurring.py → APScheduler daily cron
- frontend/src/views/AccountsView.vue → hesaplar sayfası
- frontend/src/stores/accounts.ts → Pinia accounts store
- frontend/src/lib/api/accounts.ts → API client fonksiyonları

Öğrenilen / Dikkat Edilen Konular:
- Transfer işlemi 2 ayrı Transaction row ile tutuldu; transfer_group_id ile ilişkilendirildi
- APScheduler timezone ayarı Europe/Istanbul olarak yapılandırıldı

"Gün 3 kapatıldı, 3 commit atıldı, PROGRESS güncel."
```
