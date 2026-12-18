import pandas as pd

from database import BASE_DIR, get_connection

QUERIES_PATH = BASE_DIR / "sql" / "queries.sql"

if __name__ == "__main__":
    connection = get_connection()
    queries = QUERIES_PATH.read_text(encoding="utf-8").split(";")

    for query in queries:
        if not query.strip():
            continue
        print(query.strip().splitlines()[0])
        print(pd.read_sql_query(query, connection).to_string(index=False))
        print()

    connection.close()