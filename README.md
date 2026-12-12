# Книжкова онлайн-книгарня

Навчальне сховище для варіанта № 3 дисципліни «Технології сховищ даних». Усі автори, читачі, кліки, покупки й відгуки згенеровані. Один рядок покупки відповідає одній назві книги в одному замовленні. Кількість примірників зберігається в окремому полі.

## Архітектура

Python із Faker і Pandas створює шість знімків Parquet. Генератор читає їх назад і завантажує у схему PostgreSQL `raw`. dbt створює у схемі `analytics` шість представлень staging і шість фізичних вітрин. Apache Airflow послідовно запускає завантаження, трансформацію та тести. Metabase читає вітрини для двох графіків.

| Каталог або файл | Зміст |
|---|---|
| `data_generator.py`, `data_lake/` | Відтворювана генерація, транзакційне повне завантаження, шість файлів Parquet |
| `bookstore_dbt/models/staging/` | Джерела, очищення ключів, цін та email |
| `bookstore_dbt/models/marts/` | Виміри читачів, книг та авторів, факти покупок, кліків і відгуків |
| `bookstore_dbt/tests/` | Окремі SQL-тести сум, діапазону оцінок та збереження покупок |
| `airflow/dags/bookstore_pipeline.py` | Розклад, оператори, залежності й повторна спроба через п’ять хвилин |
| `bi/` | Два аналітичні запити та скрипт для відтворення дашборду |
| `images/` | Знімки psql, Apache Airflow, Metabase та dbt Docs |
| `results/` | Контрольна вибірка місячних кількостей і рейтингу, підсумки dbt та стани задач Airflow |
| `documentation/` | Згенерований сайт dbt Docs із каталогом та маніфестом цього запуску |

## Запуск

Щоб отримати проєкт з історією всіх чотирьох лабораторних робіт, на сторінці GitHub відкрийте **Code → HTTPS**, скопіюйте адресу та виконайте `git clone <скопійована-адреса>`. Перейдіть у каталог `modern-data-stack-bookstore`.

Якщо ви отримали комплект звітів із файлом «Історія проєкту.bundle», його також можна клонувати локально командою `git clone "Історія проєкту.bundle" modern-data-stack-bookstore`.

Щоб переглянути вже збережений інтерактивний граф без запуску контейнерів, виконайте з кореня проєкту `python -m http.server 8081 --bind 127.0.0.1 --directory documentation` і відкрийте `http://127.0.0.1:8081`. Для вітрини покупок виберіть **fct_purchases → View Lineage Graph**, розгорніть граф і введіть `+fct_purchases` у полі **--select**.

Потрібні Docker із Compose та доступ до реєстру образів під час першої збірки. Контейнери використовують PostgreSQL 15, Airflow 2.10.5 і Metabase 0.58.44.x. Python-бібліотеки для генерації та dbt вказані у `requirements.txt` і встановлюються в контейнері окремо від бібліотек Airflow.

1. Скопіюйте `.env.example` як `.env`. Установіть у новому файлі непорожнє значення `PGPASSWORD`. Файл `.env` виключено з Git. Шаблон профілю dbt читає значення зі змінних середовища.
2. У корені проєкту виконайте команду. У версії Compose v1 назва команди записується через дефіс, `docker-compose`.

   ```sh
   docker compose up --build -d
   docker compose ps
   ```

3. Відкрийте Airflow за адресою `http://localhost:8080`. Для локального режиму standalone ім’я користувача — `admin`. Початковий пароль можна переглянути лише на своїй машині командою нижче. Увімкніть `bookstore_elt_pipeline`, натисніть **Trigger DAG** та відкрийте **Graph**. У завершеному запуску всі три задачі мають стан `success`.

   ```sh
   docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt
   ```

4. Щоб повторити етапи окремо, виконайте їх у контейнері Airflow. Застосовуйте команди до навчальної бази цього проєкту. Завантажувач транзакційно замінює попередній знімок у шести таблицях `raw`.

   ```sh
   docker compose exec airflow /opt/bookstore-venv/bin/python /opt/bookstore/data_generator.py
   docker compose exec -w /opt/bookstore/bookstore_dbt airflow /opt/bookstore-venv/bin/dbt debug --profiles-dir .
   docker compose exec -w /opt/bookstore/bookstore_dbt airflow /opt/bookstore-venv/bin/dbt run --profiles-dir .
   docker compose exec -w /opt/bookstore/bookstore_dbt airflow /opt/bookstore-venv/bin/dbt test --profiles-dir .
   ```

5. Для перегляду документації згенеруйте локальний сайт, скопіюйте його в окрему папку й запустіть сервер. Відкрийте `http://127.0.0.1:8081`, виберіть **fct_purchases → View Lineage Graph**, розгорніть граф і введіть `+fct_purchases` у полі **--select**.

   ```sh
   docker compose exec -w /opt/bookstore/bookstore_dbt airflow /opt/bookstore-venv/bin/dbt docs generate --static --profiles-dir .
   mkdir bookstore-docs
   docker compose cp airflow:/opt/bookstore/bookstore_dbt/target/static_index.html ./bookstore-docs/index.html
   python -m http.server 8081 --bind 127.0.0.1 --directory bookstore-docs
   ```

   Для Compose v1 файл можна скопіювати через `docker cp` за ім’ям контейнера.

6. Для Metabase відкрийте `http://localhost:3000`, створіть локального адміністратора й додайте PostgreSQL. Хост — `dwh_postgres`, порт — `5432`, база — `bookstore_dwh`, користувач — `lab_admin`, пароль береться з вашого `.env`. Створіть два **SQL question** із файлів `bi/monthly.sql` і `bi/top_readers.sql`. Для першого виберіть **Line**, X = month, Y = purchases. Для другого — **Bar**, X = full_name, Y = purchases. Збережіть обидва на дашборді «Покупки книжкової онлайн-книгарні».

   Для автоматичного відтворення обох запитань і дашборду запустіть із Python-середовища з пакетом `requests` команду `python bi/restore_dashboard.py`. Скрипт запросить вхід до локального Metabase й номер підключеної БД.

7. Команда `docker compose stop` зупиняє стенд. Команда `docker compose start` відновлює контейнери з даними в іменованих томах.

## Результати проєкту

Знімки `raw.png` та `marts.png` отримано в інтерактивному клієнті psql 15.20, відкритому у вебтерміналі тимчасової Debian-машини. Знімок `dashboard.png` показує збережений дашборд Metabase. Для `lineage.png` відкрито локальну документацію командою `dbt docs serve`, для `airflow.png` — вкладку Graph ручного запуску в Apache Airflow. Зайві поля навколо результатів обрізано.

Після повторного завантаження в raw залишилися 525 рядків про 500 різних читачів, 100 книг, 25 авторів, 5 000 покупок, 8 000 кліків та 1 500 відгуків. У 300 відгуків немає коментаря. Дві від’ємні ціни в staging замінено нулями й позначено ознакою `price_corrected`.

![Ключі читачів та якість відгуків у psql](images/raw.png)

У факті покупок збережено всі 5 000 ідентифікаторів і 12 613 примірників. Сума за очищеними цінами — 5 652 576,29 грн. Це сума за поточним знімком каталогу. Скориговані нульові ціни впливають на 98 покупок.

![Контрольні покупки та загальна сума у psql](images/marts.png)

Порядок задач у Airflow — `extract_and_load → dbt_run → dbt_test`. Для читача тести перевіряють унікальність і заповненість ключа. Додаткові тести перевіряють факти та їхні зв’язки. Усього — 45 перевірок.

![Завершений ручний запуск у Graph](images/airflow.png)

У Metabase за місяць підраховано кількість покупок. У рейтингу читачів використано JOIN із `dim_readers`. У травні зафіксовано максимум — 498 покупок. Читачка з ID 290 очолює рейтинг із 24 покупками.

![Динаміка та топ-5 читачів у Metabase](images/dashboard.png)

Граф попередників `fct_purchases` показує, що кількість походить із `raw.purchases`, а ціна — з `raw.books` через моделі `stg_books` і `dim_books`.

![Джерела та вітрини у dbt Docs](images/lineage.png)
