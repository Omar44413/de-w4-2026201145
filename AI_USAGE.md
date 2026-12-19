# Süni İntellekt İstifadəsi (AI_USAGE.md)

- **Harada istifadə olundu:** Layihə strukturunun qurulmasında, `src/extract.py` (backoff + jitter, `Retry-After`, generator pagination), `src/transform.py`, `src/load.py` (SQLite `ON CONFLICT` upsert), `dags/week4_2026201145.py` və sənəd şablonlarının hazırlanmasında.
- **Necə istifadə olundu:** Kodlar lokal mühitdə `mock_api_w4.py 2026201145` və Airflow ilə icra edilmiş, real loglar (`logs/pipeline.log`), Gold nəticələri və ekran görüntüləri fərdi ID əsasında əldə edilmişdir.
- **Anlama təsdiqi:** Bütün retry, backoff, generator pagination, Parquet tipləşdirmə, idempotent upsert və Airflow `ds` məntiqi tam başa düşülür və şifahi müdafiədə izah edilə bilər.
