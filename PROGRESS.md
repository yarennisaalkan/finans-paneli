# PROGRESS

Her oturumun başında ilk okunacak dosya. `PLAN.md` **ne yapılacağını** söyler,
bu dosya **nerdeyiz** özetini verir.

Her günün sonunda 3-4 satır not eklenir. Eski günler silinmez, tarihe göre iner.

---

## Format

Her gün için:

```
## Gün N — YYYY-MM-DD
**Yapıldı:**
- Kısa madde
- Kısa madde

**Bloke / Not:**
- Karşılaştığın engel veya karar

**Sonraki:**
- Bir sonraki oturumda ilk yapılacak
```

---

## Örnek

```
## Gün 1 — 2026-08-10
**Yapıldı:**
- Frontend + backend iskeleti kuruldu (Vite + FastAPI)
- Tailwind + shadcn-vue entegre, design-tokens.md'den CSS variables yüklendi
- Sidebar layout + Vue Router iskeleti hazır
- İlk Alembic migration (users tablosu iskelet)
- `GET /health` endpoint çalışıyor

**Bloke / Not:**
- shadcn-vue installer bir warning verdi (Node 20 uyumu), ignore edilebilir
- Renk paleti "generic SaaS" hissi verdi ama Yaren indigo'yu koruyor

**Sonraki:**
- Gün 2: Auth (JWT + refresh rotation), login sayfası
```

---

## Kayıtlar

<!-- Yeni günler buraya, en yenisi en üste -->

## Gün 1 — 2026-08-10
**Yapıldı:**
- Backend iskelet: FastAPI + SQLAlchemy + Alembic kuruldu, `GET /health` çalışıyor
- İlk Alembic migration (users tablosu iskelet) uygulandı
- Frontend iskelet: Vite + Vue 3 + TS strict mode, `@/` path alias, `lib/` katman klasörleri (api/types/schemas/business/utils)
- Tailwind v3 + shadcn-vue temel bağımlılıkları kuruldu (radix-vue, cva, clsx, tailwind-merge, lucide-vue-next)
- Renk paleti `tokens.css`'e taşındı, light/dark tema tarayıcıda doğrulandı
- Sidebar layout + Vue Router + Pinia store iskeleti (`useUiStore`) — tarayıcıda test edildi

**Bloke / Not:**
- `shadcn-vue init` CLI'ı interaktif prompt'ta takılı kaldığı için bağımlılıklar ve `components.json` manuel kuruldu
- npm otomatik Tailwind v4 kurdu ama design-tokens.md'deki config yaklaşımı v3 stiliydi (`darkMode: ['selector', ...]`, JS tailwind.config.ts) — v3'e sabitlendi
- `style.css`'te `@import` sırası hatası vardı (Tailwind direktiflerinden sonra gelmişti), düzeltildi

**Sonraki:**
- Gün 2: Auth (JWT + refresh rotation), login sayfası
