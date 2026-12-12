"""Створює відтворюваний знімок даних книгарні й завантажує його до PostgreSQL."""
from datetime import datetime, timedelta
from pathlib import Path
import os
import random

from faker import Faker
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.types import Date, DateTime, Integer, Numeric, Text

ROOT = Path(__file__).resolve().parent
LAKE = ROOT / "data_lake"
TABLES = {
    "authors": {"author_id": Integer(), "author_name": Text()},
    "books": {"book_id": Integer(), "author_id": Integer(), "title": Text(), "price": Numeric(10, 2)},
    "readers": {"reader_id": Integer(), "full_name": Text(), "email": Text(), "registered_on": Date()},
    "purchases": {"purchase_id": Integer(), "reader_id": Integer(), "book_id": Integer(), "quantity": Integer(), "purchased_at": DateTime()},
    "website_clicks": {"click_id": Integer(), "reader_id": Integer(), "book_id": Integer(), "clicked_at": DateTime()},
    "reviews": {"review_id": Integer(), "product_id": Integer(), "user_id": Integer(), "rating": Integer(), "comment": Text()},
}

def connection_url():
    return URL.create("postgresql+psycopg2", username=os.getenv("PGUSER", "lab_admin"),
                      password=os.environ["PGPASSWORD"], host=os.getenv("PGHOST", "localhost"),
                      port=int(os.getenv("PGPORT", "5432")), database=os.getenv("PGDATABASE", "bookstore_dwh"))

def generate():
    rng = random.Random(3)
    fake = Faker("uk_UA")
    fake.seed_instance(3)
    start = datetime(2026, 1, 1)
    readers = [{"reader_id": i, "full_name": fake.name(),
                "email": None if i % 10 == 0 else f"reader{i}@example.org",
                "registered_on": (start - timedelta(days=rng.randrange(1, 600))).date()} for i in range(1, 501)]
    authors = [{"author_id": i, "author_name": fake.name()} for i in range(1, 26)]
    first = ["Таємниця", "Хроніка", "Мапа", "Пам’ять", "Легенда", "Історія", "Мелодія", "Тиша", "Мова", "Казка"]
    second = ["міста", "старого саду", "озера", "Карпат", "обрію", "вітрів", "острова", "дороги", "ночі", "майстерні"]
    books = [{"book_id": i, "author_id": (i - 1) % 25 + 1,
              "title": first[(i - 1) // 10] + " " + second[(i - 1) % 10],
              "price": -1.0 if i in (38, 79) else rng.randint(7500, 78900)/100} for i in range(1, 101)]
    def event_time():
        return start + timedelta(seconds=rng.randrange(334 * 86400))
    purchases = [{"purchase_id": i, "reader_id": rng.randint(1, 500), "book_id": rng.randint(1, 100),
                  "quantity": rng.randint(1, 4), "purchased_at": event_time()} for i in range(1, 5001)]
    clicks = [{"click_id": i, "reader_id": rng.randint(1, 500), "book_id": rng.randint(1, 100),
               "clicked_at": event_time()} for i in range(1, 8001)]
    reviews = [{"review_id": i, "product_id": rng.randint(1, 100), "user_id": rng.randint(1, 500),
                "rating": rng.randint(1, 5), "comment": None if i % 5 == 0 else fake.sentence()} for i in range(1, 1501)]
    records = dict(authors=authors, books=books, readers=readers + readers[:25],
                   purchases=purchases, website_clicks=clicks, reviews=reviews)
    LAKE.mkdir(exist_ok=True)
    for name in TABLES:
        df = pd.DataFrame(records[name])
        dest = LAKE / f"raw_{name}.parquet"
        temporary = dest.with_suffix(".tmp")
        df.to_parquet(temporary, index=False)
        temporary.replace(dest)
        print(f"Кількість рядків у таблиці {name} — {len(df)}.")

def load_data_to_dwh():
    engine = create_engine(connection_url())
    try:
        with engine.begin() as conn:
            conn.execute(text("select pg_advisory_xact_lock(672403)"))
            generate()
            conn.execute(text("create schema if not exists raw"))
            for name, types in TABLES.items():
                df = pd.read_parquet(LAKE / f"raw_{name}.parquet")
                df.head(0).to_sql(name, conn, schema="raw", if_exists="append", index=False, dtype=types)
                conn.execute(text(f'truncate table raw."{name}"'))
                df.to_sql(name, conn, schema="raw", if_exists="append", index=False, dtype=types, chunksize=500)
        print("Знімок даних збережено у схемі raw.")
    finally:
        engine.dispose()

if __name__ == "__main__":
    load_data_to_dwh()
