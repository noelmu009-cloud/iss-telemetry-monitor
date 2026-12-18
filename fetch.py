import sqlite3
import requests

URL = "https://api.wheretheiss.at/v1/satellites/25544"
DB = "iss.db"


def fetch_reading():
    response = requests.get(URL, timeout=10)
    response.raise_for_status()
    data = response.json()
    return (
        data["timestamp"],
        data["altitude"],
        data["velocity"],
        data["latitude"],
        data["longitude"],
    )


def init_db(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS readings (
            timestamp INTEGER PRIMARY KEY,
            altitude REAL,
            velocity REAL,
            latitude REAL,
            longitude REAL
        )
        """
    )


def save_reading(conn, reading):
    conn.execute(
        "INSERT OR IGNORE INTO readings VALUES (?, ?, ?, ?, ?)", reading
    )
    conn.commit()


def main():
    conn = sqlite3.connect(DB)
    init_db(conn)
    reading = fetch_reading()
    save_reading(conn, reading)
    count = conn.execute("SELECT COUNT(*) FROM readings").fetchone()[0]
    print(f"Saved {reading}. Total readings: {count}")
    conn.close()


if __name__ == "__main__":
    main()