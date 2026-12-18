import logging
import sqlite3
import time

import requests

from fetch import fetch_reading, init_db, save_reading

POLL_SECONDS = 5
ALTITUDE_RANGE = (411, 412)       # km
VELOCITY_RANGE = (26500, 27000)   # km/h

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler("monitor.log"), logging.StreamHandler()],
)


def check_thresholds(reading):
    timestamp, altitude, velocity, _lat, _lon = reading
    alerts = []
    if not ALTITUDE_RANGE[0] <= altitude <= ALTITUDE_RANGE[1]:
        alerts.append(f"Altitude {altitude:.1f} km outside {ALTITUDE_RANGE}")
    if not VELOCITY_RANGE[0] <= velocity <= VELOCITY_RANGE[1]:
        alerts.append(f"Velocity {velocity:.0f} km/h outside {VELOCITY_RANGE}")
    return alerts


def main():
    conn = sqlite3.connect("iss.db")
    init_db(conn)
    logging.info("poll start")
    try:
        while True:
            try:
                reading = fetch_reading()
                save_reading(conn, reading)
                logging.info("altitude=%.1f velocity=%.0f", reading[1], reading[2])
                for alert in check_thresholds(reading):
                    logging.warning("alert: %s", alert)
            except requests.RequestException as error:
                logging.error("fetch failed: %s", error)
            time.sleep(POLL_SECONDS)
    except KeyboardInterrupt:
        logging.info("monitor stopping")
    finally:
        conn.close()


if __name__ == "__main__":
    main()