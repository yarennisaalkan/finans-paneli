# Kişisel Finans Yönetim Paneli

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Vue](https://img.shields.io/badge/Vue-3-4FC08D?logo=vuedotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-strict-3178C6?logo=typescript&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3-06B6D4?logo=tailwindcss&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-in%20development-yellow)

> Türkiye'ye özgü kişisel finans yönetim uygulaması — taksit takibi, TÜFE enflasyon düzeltmesi ve Türk bankaları için CSV import desteğiyle.

![Dashboard](docs/screenshots/dashboard.png)

---

## Öne Çıkan Özellikler

- 💳 **Taksit takibi** — Kredi kartı harcamalarını taksit planıyla izler; ekstre kesim ve son ödeme günlerini hesaba katar
- 📊 **"Pahalıya mı Çıkacak?" Simülatörü** — Peşin alıp yatırım yapmak mı, taksitle almak mı daha avantajlı? Enflasyon düzeltmeli (reel) karşılaştırma
- 💡 **TÜFE Enflasyon Düzeltmesi** — Raporlarda nominal / reel görünüm, TCMB EVDS verisiyle
- 📥 **CSV Import** — Garanti ve İş Bankası ekstrelerini normalize edip kural tabanlı motorla otomatik kategorize etme
- 🏦 **Çoklu Hesap + Transfer** — Nakit, banka hesabı ve dijital cüzdanlar arası transfer takibi
- 📈 **Yatırım Takibi** — Döviz, altın ve kripto; ortalama maliyet, kağıt üstü ve gerçekleşen kâr/zarar
- 🎯 **Bütçe + Rollover** — Kategori bazlı limit, harcanmayan tutarın sonraki aya devri
- 🔁 **Abonelikler ve Tekrarlayan İşlemler** — APScheduler ile otomatik kayıt, yenileme öncesi hatırlatma
- 🗓️ **Renkli Kategori Takvimi** — Günlük harcamaların kategori renkleriyle ay görünümü, gün notları
- 🩺 **Finansal Sağlık Skoru** — Tasarruf oranı, acil durum fonu, bütçe uyumu ve borç yükünden 100 üzerinden skor
- 🔔 **Bildirimler + Aylık Kapanış** — Bütçe aşımı ve abonelik uyarıları (uygulama içi + e-posta), ay sonu özeti
- 🔐 **Kimlik Doğrulama** — JWT + refresh token rotasyonu, "Beni hatırla", şifre sıfırlama akışı
- 🌙 **Karanlık Mod**, CSV dışa aktarma, responsive arayüz

---

## Ekran Görüntüleri

| Dashboard (karanlık mod) | Simülatör |
|---|---|
| ![Dashboard karanlık mod](docs/screenshots/dashboard-dark.png) | ![Pahalıya mı Çıkacak simülatörü](docs/screenshots/simulasyon.png) |
| **Raporlar (nominal / reel)** | **Yatırımlar** |
| ![Raporlar](docs/screenshots/raporlar.png) | ![Yatırımlar](docs/screenshots/yatirimlar.png) |
| **Kategori Takvimi** | |
| ![Takvim](docs/screenshots/takvim.png) | |

---

## Teknoloji

### Backend
- Python 3.11+, FastAPI, Pydantic v2
- SQLAlchemy 2.x + Alembic + SQLite
- python-jose (JWT auth) + bcrypt
- APScheduler (tekrarlayan işlemler, bildirim ve fiyat güncelleme job'ları)
- httpx (TCMB, GoldAPI, CoinGecko gibi dış API'ler)

### Frontend
- Vue 3 (Composition API + `<script setup>`)
- TypeScript (strict), Vite
- Tailwind CSS v3 + shadcn-vue
- Pinia (state), Vue Router
- vue-echarts (grafikler)
- VeeValidate + Zod (form doğrulama)

### Mimari Notu
Frontend'in `src/lib/` katmanı framework-bağımsız TypeScript modülleridir (API client, iş mantığı, tipler, Zod şemaları). Vue component'leri yalnızca bu fonksiyonları çağırır; böylece iş mantığı arayüzden ayrı test edilebilir ve olası bir React geçişinde olduğu gibi taşınabilir.

```
finans-paneli/
├── backend/
│   ├── app/
│   │   ├── models/      # SQLAlchemy modelleri
│   │   ├── routers/     # REST endpoint'leri (/api/...)
│   │   ├── services/    # İş mantığı (bakiye, bütçe, CSV import, raporlar)
│   │   └── jobs/        # APScheduler job'ları
│   ├── alembic/         # Veritabanı migration'ları
│   └── scripts/         # Demo veri scripti
└── frontend/
    └── src/
        ├── lib/         # Framework-bağımsız katman (api, business, schemas, types)
        ├── views/       # Sayfalar
        ├── components/  # Tekrar kullanılan bileşenler
        └── stores/      # Pinia store'ları
```

---

## Kurulum

### Ön gereksinimler
- Node 20+
- Python 3.11+
- Git

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

API dokümantasyonu (Swagger): `http://localhost:8000/docs`

### Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Backend `http://localhost:8000`, frontend `http://localhost:5173` üzerinde çalışır.

### Demo verisi (opsiyonel)
6 aylık gelir/gider geçmişi, taksitli kart harcaması, bütçe, hedef ve yatırım içeren örnek veri seti:

```bash
cd backend
python scripts/seed_demo.py
```

Giriş: `test@example.com` / `sifre1234`

### Opsiyonel ortam değişkenleri
`backend/.env` içinde boş bırakılabilir; boşken uygulama yedek değerlerle / konsola log basarak çalışır:

| Değişken | Ne için |
|---|---|
| `EVDS_API_KEY` | TCMB EVDS'den TÜFE verisi |
| `GOLDAPI_KEY` | Güncel altın fiyatı |
| `SMTP_*` | E-posta bildirimleri ve şifre sıfırlama |

---

## Yol Haritası

Bu sürüm 15 günlük bir sprint'in çıktısıdır. Sonraki fazlar:

### Faz 3 — Ürünü Zenginleştir
- Ortak bütçe modülü (çift / ev arkadaşı)
- Fiş/makbuz upload
- Alt kategori sistemi
- Push notification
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

Issue takibi: [GitHub Issues](https://github.com/yarennisaalkan/finans-paneli/issues)

---

## Geliştirici

**Yaren Nisa Alkan** — Bilgisayar Mühendisliği, Recep Tayyip Erdoğan Üniversitesi<br>
[GitHub](https://github.com/yarennisaalkan)

---

## Lisans

MIT License — detaylar için [LICENSE](LICENSE) dosyasına bakın.
