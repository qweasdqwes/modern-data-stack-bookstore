"""Відтворює два аналітичні запити й панель у Metabase після підключення бази даних."""
import getpass
import os
from pathlib import Path
import requests

root = Path(__file__).resolve().parent
url = os.getenv("METABASE_URL", "http://127.0.0.1:3000").rstrip("/")
s = requests.Session()
def call(method, path, **kwargs):
    response = s.request(method, url + "/api/" + path, timeout=120, **kwargs)
    response.raise_for_status()
    return response.json()

def main():
    name = input("Електронна адреса для входу в Metabase: ").strip()
    token = call("POST", "session", json={"username": name, "password": getpass.getpass("Пароль для входу в Metabase: ")})["id"]
    s.headers.update({"X-Metabase-Session": token})
    try:
        dbs = [d for d in call("GET", "database")["data"] if d["engine"] == "postgres"]
        for db in dbs:
            print(db["id"], db["name"])
        db_id = int(input("Номер бази PostgreSQL зі списку: "))
        if db_id not in {d["id"] for d in dbs}:
            raise ValueError("Виберіть зі списку номер підключеної бази PostgreSQL.")
        cards = call("GET", "card")
        if isinstance(cards, dict):
            cards = cards["data"]
        ids = []
        for filename, title, style, dimension in [
            ("monthly.sql", "Динаміка покупок за місяцями", "line", "month"),
            ("top_readers.sql", "Топ-5 читачів за кількістю покупок", "bar", "full_name"),
        ]:
            query = (root / filename).read_text(encoding="utf-8")
            if style == "bar":
                query = "select full_name, purchases from (" + query + ") t order by purchases desc, reader_id"
            saved = next((c for c in cards if c["name"] == title and c.get("database_id") == db_id), None)
            if saved is None:
                saved = call("POST", "card", json={
                    "name": title, "display": style, "dataset_query": {
                        "type": "native", "database": db_id, "native": {"query": query, "template-tags": {}}
                    }, "visualization_settings": {"graph.dimensions": [dimension], "graph.metrics": ["purchases"],
                       "graph.show_values": style == "bar", "graph.y_axis.title_text": "Кількість покупок",
                       "graph.x_axis.title_text": "Місяць" if style == "line" else "Читач"}
                })
            result = call("POST", f"card/{saved['id']}/query", json={"parameters":[]})
            if result.get("status") != "completed":
                raise RuntimeError(f"Не вдалося виконати запит «{title}».")
            ids.append(saved["id"])
        title = "Покупки книжкової онлайн-книгарні"
        boards = call("GET", "dashboard")
        if isinstance(boards,dict): boards = boards["data"]
        board = next((d for d in boards if d["name"] == title), None)
        if board is None:
            board = call("POST","dashboard",json={"name":title})
        board = call("GET", f"dashboard/{board['id']}")
        existing = board["dashcards"]
        present = {c["card_id"] for c in existing}
        next_row = max((c["row"] + c["size_y"] for c in existing), default=0)
        extra = [dict(id=-i-1,card_id=cid,row=next_row,col=i*12,size_x=12,size_y=8,
                      parameter_mappings=[],visualization_settings={},series=[])
                 for i,cid in enumerate(ids) if cid not in present]
        if extra:
            call("PUT", f"dashboard/{board['id']}", json={"dashcards":existing+extra})
        print(f"{url}/dashboard/{board['id']}")
    finally:
        s.delete(url + "/api/session", timeout=20)
if __name__ == "__main__": main()
