# Həftə 4 Hesabatı — Etibarsız API-dən İdempotent Pipeline

- **Tələbə ID:** M2026201145 (`mock_api_w4.py` üçün `2026201145`)
- **Şəhər / Sensor sayı:** Quba / 4 sensor (`S58-1`, `S58-2`, `S58-3`, `S58-4`)
- **Bir günün səhifə sayı (`per_page=20`):** 5 səhifə (gündə 96 sətir: ilk 4 səhifədə 20, 5-ci səhifədə 16 sətir)

## 1. API və Log Statistikası (`logs/pipeline.log` əsasında)
- Cəmi göndərilən sorğu sayı: 54
- `429 Too Many Requests` sayı: 3
- `503 Service Unavailable` sayı: 6
- Cəmi təkrar cəhd (retry) sayı: 9
- Ən uzun gözləmə müddəti: 2.497 saniyə

## 2. Gold Cədvəli Nəticələri (`2026-11-01` – `2026-11-07`)
- `gold_sensor_daily` sətir sayı (`COUNT(*)`): 28
- Eyni gün (`2026-11-03`) iki dəfə icra edildikdən sonra `COUNT(*)` dəyişməz qaldı (`screenshots/01_idempotency.png`).
- PM2.5 > 35 həddini ən çox aşan sensor və gün: `S58-2`, `2026-11-05` tarixində (11 saat `PM2.5 > 35`, maksimum `PM2.5 = 49.3`, orta temperatur `14.7°C`).

## 3. "Maraqlı məsləhətlər" bölməsindən öyrəndiklərim
- **`curl -i`:** Python kodu yazmadan cavabın status kodunu və `Retry-After: 2` başlığını terminalda birbaşa görməyi öyrəndim.
- **`tenacity` kitabxanası:** Öz əl ilə yazdığım backoff+jitter kodunu `src/retry_tenacity.py`-dakı `tenacity` dekoratoru ilə müqayisə etdim və deklarativ retry yazmağın nə qədər qısa olduğunu gördüm.