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

## Ek İstekler (Gün 15 sonrası, Gün 16'dan önce) — 2026-08-20
**Yapıldı:**
- Bug düzeltme: "Beni hatırla" — token her durumda `localStorage`'da tutuluyordu, işaretlenmese bile tarayıcı kapanınca oturum devam ediyordu; işaretsizken `sessionStorage`'a taşındı (backend zaten doğru çalışıyordu, sorun frontend saklama katmanındaydı)
- Şifremi Unuttum akışı: `/api/auth/forgot-password` + `/api/auth/reset-password`, PasswordResetToken modeli (1 saat geçerli, tek kullanımlık), email numaralandırma saldırısına karşı her zaman aynı cevap
- SMTP email altyapısı (`services/email.py`) — goldapi/EVDS ile aynı desen: key/host yoksa konsola loglanır, eklenince kod değişmeden gerçek gönderime geçer
- Email bildirimleri: abonelik yenilenmeden 3 gün önce, bütçe aşımında — mevcut `sync_notifications` idempotent mekanizmasına entegre edildi, günlük cron ile de tetikleniyor (uygulamayı açmayan kullanıcılar için)
- Renkli kategori takvimi (`/takvim`) — ay ızgarası, her günün kategorilerine göre renkli noktalar, gün detay paneli. **Karar (2026-08-20): PLAN.md'de Faz 3'e ertelenmiş bir özellikti (tahmini 2 gün), kullanıcı isteğiyle kapsama alındı ve PLAN.md güncellendi.**

**Bloke / Not:**
- Gerçek SMTP kimlik bilgileri yok — email'ler şu an sadece konsola loglanıyor (mock). Gerçek gönderim için `.env`'de `SMTP_HOST` vb. doldurulmalı.
- Windows konsolunda Türkçe karakterler bazen bozuk görünüyor (log satırlarında) — bu bir görüntüleme sorunu, DB'deki veri UTF-8 olarak doğru saklanıyor (sqlite3 ile doğrulandı)

**Sonraki:**
- Gün 16: Deploy + Sunum + Roadmap

## Gün 15 — 2026-08-16
**Yapıldı:**
- Ayarlar sayfası: dark mode toggle (localStorage kalıcı), CSV export (işlemleri dışa aktar), veri silme ("SİL" yazarak onaylanan modal — tüm işlemleri sil / tek hesabı sıfırla)
- Aylık Kapanış modalı: Dashboard'a her ay ilk girişte (localStorage ile bir daha gösterilmiyor) önceki ayın harcaması + aşılan bütçe listesi
- Toast bildirim sistemi (`useToastStore` + `ToastContainer.vue`), Ayarlar aksiyonlarına bağlandı
- Skeleton loading (Dashboard), boş durum tasarımları denetlendi (12/18 sayfada zaten vardı, ek iş gerekmedi)
- Responsive kontrol: mobilde (375px) yatay taşma yok
- Bug düzeltme: dark mode toggle knob'u tarayıcı varsayılan `<button>` padding'i yüzünden track dışına taşıyordu — `p-0 border-0` + elle `left-0.5` ile düzeltildi

**Bloke / Not:**
- Veri silme kapsamı: Transaction tablosu + bağlı CardPayment/InvestmentTransaction siliniyor, ama GoalContribution'a dokunulmuyor (hedef ilerlemesi Transaction'a bağlı değil, "işlem" sayılmıyor)

**Sonraki:**
- Gün 16: Deploy + Sunum + Roadmap

## Gün 14 — 2026-08-16
**Yapıldı:**
- Karar: Garanti/İş Bankası CSV formatı doğrulanamadığı için genel/esnek format + kolon eşleştirme ekranı seçildi (kullanıcıyla konuşulup onaylandı)
- CSV Import: sniff → preview → confirm akışı, otomatik kolon algılama, TR sayı/tarih formatı ayrıştırma, import sırasında auto-categorization, hatalı satır işaretleme
- Mükerrer koruması: önizlemede mevcut işlemlerle (tarih+tutar+tür+açıklama) eşleşen satırlar "Olası mükerrer" rozetiyle işaretlenip varsayılan olarak seçimden çıkarılıyor (kullanıcı isteğiyle eklendi)
- TÜFE entegrasyonu: TCMB EVDS wrapper'ı (key yoksa mock %50 yıllık enflasyon endeksi — goldapi kararıyla aynı desen)
- Raporlar'da Nominal/Reel toggle — geçmiş ayların tutarları bugünün TL değerine çevriliyor
- Bug düzeltme: `apiFetch` her istekte `Content-Type: application/json` zorluyordu, bu FormData (dosya) upload'larını bozuyordu
- Bug düzeltme: CSV import başarı mesajı yanlış `v-if` bloğunun içindeydi, form resetlenince mesaj görünmeden kayboluyordu

**Bloke / Not:**
- Gerçek banka CSV formatı doğrulanamadı (internet erişimi yok) — kullanıcı gerçek dosyayla test ederse format farklıysa kolon eşleştirme ekranından elle düzeltebilir

**Sonraki:**
- Gün 15: Aylık Kapanış + Ayarlar + Polish

## Gün 13 — 2026-08-16
**Yapıldı:**
- PLAN.md gün numaralandırma tutarsızlığı düzeltildi: Faz 2'nin günleri (Simülatör/CSV Import/Kapanış+Ayarlar/Deploy) Faz 1'in Gün 11-12 birleşmesi yüzünden bir kaymıştı, 13-16'ya kaydırıldı — toplam "15 gün" yerine "16 gün" oldu
- Karar: Simülatör "Peşin vs Taksitli alım" karşılaştırması olarak kapsamlandı (kullanıcıyla konuşulup onaylandı)
- `lib/business/simulator.ts`: bileşik faiz + enflasyon düzeltmesi (reel değer) matematiği, 4 senaryo (Altın/Fon/Mevduat/Borç Kapama)
- Slider'lı interaktif UI, sonuç kartları (en avantajlıdan en az avantajlıya sıralı) + aylara göre reel bakiye çizgi grafiği

**Bloke / Not:**
- Yok

**Sonraki:**
- Gün 14: CSV Import + TÜFE

## Gün 11-12 — 2026-08-16
**Yapıldı:**
- Dashboard: KPI kartları (bakiye, ay gelir/gider + delta), kural tabanlı Finansal Sağlık Skoru (5 metrik × 20 puan: tasarruf oranı/bütçe uyumu/likidite/borç yükü/hedef ilerlemesi), Gelir-Gider grafiği, kategori pie, Yaklaşan Ödemeler feed'i
- Raporlar: Aylık Karşılaştırma (son 6 ay), 12 Aylık Trend, Kategori Dağılımı
- Profil: ad + para birimi düzenleme, şifre değiştirme (User modeline `name`/`currency` kolonu eklendi)
- Bildirimler: kural tabanlı üretim (bütçe aşımı/yaklaşan ödeme/deneme sonu/hedef tamamlanma), okundu/okunmadı, sidebar rozeti
- Bug düzeltme: echarts'ta `LineChart` serisi kayıtlı değildi (Trend grafiği sessizce patlıyordu)

**Bloke / Not:**
- Yok

**Sonraki:**
- Gün 13: Simülatör

## Gün 9-10 — 2026-08-16
**Yapıldı:**
- TCMB/goldapi/CoinGecko wrapper'ları + PriceCache + günlük cron + fallback
- Investment/InvestmentTransaction modelleri, ortalama maliyet, gerçekleşen/kağıt üstü k/z
- Kritik düzeltme: Yatırım alım/satımı artık gerçek Transaction'a bağlı — hesap seçimi zorunlu, bakiyeyi etkiliyor, Gelirler/Giderler/İşlemler'de görünüyor (kullanıcının bulduğu mimari eksiklik)
- Yatırımlar sayfası: Güncel Kurlar widget'ı, varlık dağılımı pie, işlem geçmişi tablosu
- Bug düzeltme: Miktar input'unda step/min uyumsuzluğu ("1e-8" görüntü hatası + sessiz submit engeli)
- İşlemler sayfası: tarih filtresi reaktif watch'a taşındı (native change event güvenilmezdi), gelecek taksitler varsayılan gizli + "Planlanan" rozetiyle isteğe bağlı

**Bloke / Not:**
- Gün 9-10 ilk "tamamlandı" ilanından sonra kullanıcı geri dönüp mimari eksikliği fark etti — gün resmi olarak kapatılmadan önce düzeltmeler tamamlandı, bu ders alındı: "tamamlandı" demeden önce kullanıcının gerçek kullanım senaryolarını (alım/satımın hesaba yansıması gibi) düşün

**Sonraki:**
- Gün 11-12: Dashboard + Raporlar + Profil + Bildirimler

## Gün 8 — 2026-08-15
**Yapıldı:**
- Karar: Abonelikler ayrı Subscription tablosu (RecurringTransaction'dan bağımsız, kendi cron'u) — PLAN.md'ye işlendi
- Subscription modeli + yenileme cron'u (RecurringTransaction'daki catch-up mantığının aynısı)
- Yıllık toplam maliyet hesabı, deneme sonu takibi ("N gün sonra ücretli olacak")
- Bütçeye otomatik yansıma ekstra kod gerektirmedi — abonelik faturaları normal kategori bazlı Transaction, Gün 7'deki bütçe sistemi otomatik görüyor
- Frontend: Abonelikler sayfası (aktif/pasif ayrımı, deneme rozetleri, hesap/kart seçimli form)
- Demo seed'e 3 abonelik eklendi (Netflix/hesap, Spotify/kart, Disney+/deneme süresinde)

**Bloke / Not:**
- Yok

**Sonraki:**
- Gün 9-10: Yatırım + Dış API'ler (TCMB, goldapi.io, CoinGecko)

## Gün 7 — 2026-08-14
**Yapıldı:**
- Karar: Finansal Hedef ilerlemesi bağımsız sayı (GoalContribution toplamı), hesap bakiyesine bağlı değil — PLAN.md'ye işlendi
- Bütçe: kategori bazlı aylık limit, runtime hesaplama (Account bakiyesiyle aynı "her istekte hesapla" mantığı), rollover (önceki ayın kalanı tek seviye ekleniyor), 3 durumlu aşım (normal/uyarı ≥%80/aşıldı ≥%100)
- Finansal Hedefler: GoalContribution ile bağımsız birikim takibi, aylık ortalama hıza göre tahmini bitiş tarihi, opsiyonel görüntüleme-amaçlı hesap ilişkilendirme
- Frontend: Bütçe sayfası (progress bar + karşılaştırma grafiği), Hedefler sayfası (progress bar + para ekle/çıkar + tahmini bitiş)
- Bug düzeltme: `BarChart.vue`'ya geçirilen `var(--income)` gibi CSS-variable renkleri echarts canvas'ta çözülemiyordu (Gelirler/Giderler grafiklerini de sessizce etkiliyordu) — `resolveColor()` ile düzeltildi
- Demo seed script'e 3 bütçe (aşım/uyarı/rollover) + 1 hedef eklendi
- Backend testleri: aşım/uyarı eşikleri, rollover hesabı, tahmini bitiş tarihi — hepsi curl ile doğrulandı

**Bloke / Not:**
- Yok

**Sonraki:**
- Gün 8: Abonelikler (Subscription model, yenileme cron, yıllık maliyet, deneme sonu takibi)

## Gün 5-6 — 2026-08-14
**Yapıldı:**
- Karar: Taksit modeli Parent+N child Transaction (transfer kararıyla tutarlı) — PLAN.md'ye işlendi
- Card + CardPayment modelleri, Transaction'a card_id/installment_*/card_payment_id kolonları, account_id nullable
- Ekstre kesim/son ödeme tarihi hesaplama servisi, taksit kuruş bölünmesi (son taksit kalanı üstleniyor)
- Kart borcu = harcamalar (parent hariç) − ödemeler; limit = credit_limit − borç
- Kritik düzeltme: kart ödemesi hem kendisi gider hem taksitler zaten gider sayıldığı için çifte sayım oluyordu — `card_payment_id` ile transfer gibi hariç tutuldu
- Frontend: Kartlar listesi (borç/limit progress bar), kart detay (harcama listesi, taksit takvimi, devam eden taksitler, kategori pie), Gelirler/Giderler/İşlemler'e arama+toplu seçim+satır içi düzenleme (ortak `useBulkSelection` composable)
- Sidebar kontrast bug'ı düzeltildi (opacity modifier CSS-variable renklerle çalışmıyordu — `--text-sidebar-faint` token eklendi), sidebar `sticky` yapıldı
- Gelirler'e kategori pie chart + her iki sayfaya aylık filtre eklendi
- Demo seed script'i yazıldı (6 ay gelir/gider, taksitli kart harcaması, tekrarlayan işlemler)
- DB bir kez sıfırlandı (test verisiydi, gerçek veri yoktu)

**Bloke / Not:**
- Test sırasında login formunda bazen tıklamanın submit'i tetiklemediği görüldü (JS click ile çözüldü) — gerçek kullanımda sorun olursa tekrar bakılacak
- SQLite batch mode'da isimsiz FK constraint hatası (birkaç migration'da elle isim verildi)

**Sonraki:**
- Gün 7: Bütçe + Finansal Hedefler

## Gün 3-4 — 2026-08-11
**Yapıldı:**
- Veri modelleme kararları: Transfer = 2 Transaction satırı (transfer_group_id), Bakiye = her istekte hesaplama (PLAN.md'ye işlendi)
- Backend: Account CRUD + anlık bakiye, Category + seed, Transaction CRUD + filtreler, transfer endpoint, kural tabanlı kategorizasyon, recurring + APScheduler cron
- Gelir kategorileri (Maaş/Freelance/Kira Geliri/Faiz/Diğer) + gider Kira; seed "reconcile" (eski gelir temizlendi); kategorizasyon tür-duyarlı
- Frontend: Gelirler (grafik+tekrarlayan gelir), Giderler (grafik+kategori pie+toplu seçim+satır içi düzenleme+arama), İşlemler (tümü listesi, tür/kategori/tarih filtresi), Hesaplar (transfer buraya taşındı)
- Gruplu collapsible sidebar (Para Yönetimi/Planlama/Analiz/Sistem, ileriki sayfalar "yakında"), TR para/tarih formatı, vue-echarts grafikler
- Bakiye tutarlılığı script ile doğrulandı; tüm akışlar tarayıcıda test edildi
- PLAN.md: Hedefler (Gün 7), Profil+Bildirimler (Gün 11-12), Ayarlar (Gün 14), gün kaydırma, navigasyon yapısı bölümü

**Bloke / Not:**
- `passlib`→`bcrypt` (Py 3.13 uyumu), SQLite tz-naive datetime düzeltmesi (Gün 2'den taşındı)
- Pydantic'te `date` alanı `date` tipini gölgeliyordu → `datetime.date` kullanıldı
- Sidebar collapse test ortamında 224px'te takılı göründü ama gerçek tarayıcıda 64px'e iniyor (Browser pane görünmediği için CSS transition ilerlemiyor — test artefaktı)
- API client'a otomatik JWT header + 401'de refresh-retry eklendi

**Sonraki:**
- Gün 5-6: Kartlar + Taksit (Card modeli, limit takibi, taksit takvimi). Bu günde taksit modeli kararı gelecek.

## Gün 2 — 2026-08-10
**Yapıldı:**
- RefreshToken modeli (jti, expires_at, revoked, remember_me) + migration — DB-tracked rotation
- bcrypt ile şifre hash/verify, python-jose ile access/refresh JWT oluşturma
- `/api/auth/register|login|refresh|logout|me` endpoint'leri
- Protected route middleware (`get_current_user` dependency)
- "Beni hatırla" checkbox — kısa/uzun refresh süresi RefreshToken.remember_me üzerinden
- Frontend: `useAuthStore` (Pinia), VeeValidate+Zod ile Login sayfası, router auth guard (nested route + AppLayout)
- Sidebar'a çıkış butonu eklendi
- Sidebar hover rengi düzeltildi: `--bg-hover` (light tema rengi) yerine `bg-white/10` — koyu sidebar zemininde daha profesyonel duruyor
- Uçtan uca tarayıcıda test edildi: login → dashboard → sayfa yenileme → logout

**Bloke / Not:**
- `passlib` Python 3.13'teki güncel `bcrypt` ile uyumsuz çıktı (`__about__` attribute hatası, bilinen bakımsız kütüphane sorunu) — `passlib` kaldırıldı, `bcrypt` doğrudan kullanıldı
- SQLite `DateTime(timezone=True)` kolonları okurken tzinfo'yu düşürüyor, `stored.expires_at < datetime.now(timezone.utc)` karşılaştırması `TypeError` verdi — okurken `.replace(tzinfo=timezone.utc)` ile düzeltildi
- Yerel çalıştırma notu: backend venv klasörü `venv` (nokta yok), `.venv\Scripts\activate` değil `venv\Scripts\activate` kullanılmalı

**Sonraki:**
- Gün 3-4: Hesaplar + Gelir/Gider (Account model, transfer, Category, Transaction, recurring). Bu günde transfer modeli ve bakiye hesabı kararları gelecek.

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
