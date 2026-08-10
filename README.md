# Kişisel Finans Yönetim Paneli

> Türkiye'ye özgü kişisel finans yönetim uygulaması — taksit takibi, TÜFE enflasyon düzeltmesi ve Türk bankaları için CSV import desteğiyle.

**Durum:** 🚧 Geliştirme aşamasında (15 günlük sprint)

<!-- Gün 15'te doldurulacak: rozet - deploy URL, build status, license -->

---

## Öne Çıkan Özellikler

<!-- Gün 15'te doldurulacak: ekran görüntüleri + kısa açıklamalar -->

- 💳 **Taksit takibi** — Türkiye'ye özgü, kart kullanımının büyük kısmı taksitli
- 📊 **"Pahalıya mı Çıkacak?" Simülatörü** — Yatırım/borçlanma stratejilerini interaktif karşılaştırma
- 📥 **CSV Import** — Garanti ve İş Bankası ekstrelerini normalize edip otomatik kategorize etme
- 🏦 **Çoklu Hesap + Transfer** — Nakit, banka hesabı ve dijital cüzdanlar arası transfer takibi
- 📈 **Yatırım Takibi** — TCMB döviz, GoldAPI altın, CoinGecko kripto entegrasyonu
- 🎯 **Bütçe + Rollover** — Kategori bazlı limit, aylık artan devir
- 🔔 **Aylık Kapanış** — Ay sonu ritüeli, bir sonraki ayın planını tetikler
- 💡 **TÜFE Enflasyon Düzeltmesi** — "Reel vs nominal" karşılaştırma, TCMB EVDS verisiyle

---

## Ekran Görüntüleri

<!-- Gün 15'te doldurulacak -->
_Yakında..._

---

## Demo

<!-- Gün 15'te doldurulacak: Loom video linki + canlı demo URL -->
_Yakında..._

---

## Teknoloji

### Backend
- Python 3.11+, FastAPI
- SQLAlchemy 2.x + Alembic + SQLite
- python-jose (JWT auth)
- APScheduler (cron job'ları)
- httpx (dış API'ler)

### Frontend
- Vue 3 (Composition API + `<script setup>`)
- TypeScript, Vite
- Tailwind CSS + shadcn-vue
- Pinia (state), Vue Router
- vue-echarts (grafikler)
- VeeValidate + Zod (form validation)

### Mimari Notu
Frontend'in `src/lib/` katmanı framework-bağımsız TypeScript modülleridir (API client, business logic, tipler, Zod şemaları). Bu tasarım, gelecekte olası bir React geçişini kolaylaştırır.

---

## Kurulum

### Ön gereksinimler
- Node 20+
- Python 3.11+
- Git

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Backend `http://localhost:8000`, frontend `http://localhost:5173` üzerinde çalışır.

---

## Yol Haritası

Bu sürüm 15 günlük bir sprint'in çıktısıdır. Aşağıdaki özellikler yol haritasında yer alıyor:

### Faz 3 — Ürünü Zenginleştir
- Harcama alışkanlığı heatmap görünümü
- Ortak bütçe modülü (çift / ev arkadaşı)
- Renkli kategori takvimi
- Fiş/makbuz upload
- Alt kategori sistemi
- Push notification + email bildirimler
- Basit gamification (streak, rozetler)

### Faz 4 — AI/ML
- ML tabanlı otomatik kategori tespiti (embedding + kNN)
- Zaman serisi anomali tespiti (SARIMA/Prophet + Isolation Forest)
- XAI destekli finansal uyarılar (SHAP)
- Ses ile işlem girişi (Web Speech API + NLP)

### Faz 5 — Production-Grade
- PostgreSQL migration
- Celery + Redis (uzun job'lar)
- Offline-first (IndexedDB + service worker)
- AES-256 field-level encryption
- Rate limiting + Sentry + structured logging

Detaylı özellik listesi ve issue takibi: [GitHub Issues](#) <!-- Gün 15'te link eklenecek -->

---

## Geliştirici

**Yaren Nisa Alkan** — Recep Tayyip Erdoğan Üniversitesi, Bilgisayar Mühendisliği

<!-- Gün 15'te: LinkedIn, GitHub, portföy site linkleri -->

---

## Lisans

<!-- Karar verilecek: MIT? -->
