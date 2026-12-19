# Qərar jurnalı (DECISIONS.md)

## 1. Retry sayı və gecikmə strategiyası
- **Qərar:** Maksimum 6 təkrar cəhd (`MAX_RETRIES=6`), `timeout=5s`, `429` cavabında `Retry-After` başlığına hörmət + kiçik jitter, `503` və şəbəkə xətalarında isə eksponensial backoff + Full Jitter (`BASE_BACKOFF=1s`, `MAX_BACKOFF=30s`).
- **Rədd edilən alternativ:** Sabit 2 saniyə gözləmə və ya limitsiz retry.
- **Səbəb:** Sabit gözləmədə bütün klientlər eyni anda təkrar sorğu göndərir ("thundering herd"); jitter yükü paylayır, `MAX_RETRIES=6` isə qalıcı xəta zamanı sonsuz dövrün qarşısını alır.

## 2. İdempotentlik üsulu
- **Qərar:** Gold cədvəlində `(sensor, day)` kompozit `PRIMARY KEY` və SQLite `INSERT ... ON CONFLICT(sensor, day) DO UPDATE SET ...` upsert mexanizmi.
- **Rədd edilən alternativ:** Sadə `INSERT` və ya bütün cədvəli `DELETE/TRUNCATE` etmək.
- **Səbəb:** Upsert eyni günü iki dəfə icra etdikdə dublikat yaratmır, `COUNT(*)` sabit qalır və digər günlərin datasına toxunmur.

## 3. Partisiyalama
- **Qərar:** Bronze (`data/bronze/<tarix>/page_<n>.json`) və Silver (`data/silver/day=<tarix>/readings.parquet`) qatlarında gün (`YYYY-MM-DD`) üzrə qovluq partisiyalaması.
- **Rədd edilən alternativ:** Bütün günləri tək bir böyük faylda saxlamaq.
- **Səbəb:** Airflow backfill zamanı hər `ds` günü müstəqil şəkildə yenidən emal edilə bilir.
