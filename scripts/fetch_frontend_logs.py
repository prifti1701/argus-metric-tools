import os
from argus.tools.logs import LogConnector
from argus.persistence.database import Database
from dotenv import load_dotenv
from pathlib import Path

# Load .env from the project root and override pre-exported shell vars.
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env", override=True)

def save_logs_to_db(results: dict, retention_minutes: int = 60):
    """
    Save fetched logs to the SQLite database.

    Args:
        results (dict): The logs fetched from Elasticsearch.
        retention_minutes (int): Keep only this many minutes of log rows.
    """
    db = Database()
    db.connect()

    try:
        db._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                http_status_code INTEGER,
                request_duration REAL,
                app_name TEXT
            )
            """
        )
        db._conn.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_logs_timestamp
            ON logs (timestamp)
            """
        )
        for hit in results.get("hits", {}).get("hits", []):
            log_entry = hit["_source"]
            db._conn.execute(
                """
                INSERT INTO logs (timestamp, http_status_code, request_duration, app_name)
                VALUES (?, ?, ?, ?)
                """,
                (
                    log_entry.get("@timestamp") or log_entry.get("timestamp"),
                    log_entry.get("httpStatusCode"),
                    log_entry.get("requestDuration"),
                    log_entry.get("appName"),
                ),
            )

        # Retention: purge rows older than the configured time window.
        db._conn.execute(
            """
            DELETE FROM logs
            WHERE datetime(replace(replace(timestamp, 'T', ' '), 'Z', ''))
                  < datetime('now', ?)
            """,
            (f"-{retention_minutes} minutes",),
        )
        db._conn.commit()
    finally:
        db.close()

def main():
    # Elasticsearch connection details
    es_host = os.getenv("ES_HOST", "localhost")
    es_port = int(os.getenv("ES_PORT", 9200))
    es_user = os.getenv("ES_USER", None)
    es_password = os.getenv("ES_PASSWORD", None)
    es_scheme = os.getenv("ES_SCHEME") or "https"
    es_path_prefix = os.getenv("ES_PATH_PREFIX", "")

    # Initialize LogConnector
    connector = LogConnector(
        host=es_host,
        port=es_port,
        username=es_user,
        password=es_password,
        scheme=es_scheme,
        path_prefix=es_path_prefix,
    )

    # Elasticsearch index, app name, and timeframe
    index = os.getenv("ES_INDEX", "frontend-logs")
    app_name = os.getenv("APP_NAME", "my-app")
    timeframe = "5m"
    retention_minutes = int(os.getenv("LOG_RETENTION_MINUTES", "60"))

    # Fetch frontend errors
    results = connector.fetch_frontend_errors(index=index, app_name=app_name, timeframe=timeframe)

    # Save results to the database
    save_logs_to_db(results, retention_minutes=retention_minutes)

    print(f"Logs saved to the database. Retention applied: {retention_minutes} minutes.")

if __name__ == "__main__":
    main()