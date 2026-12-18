"""Optional scheduled console report. Install 'schedule' to use this script."""
import time
from datetime import datetime
from database.connection import init_db, get_session
from analytics.business_reports import business_summary

def print_report():
    init_db()
    with get_session() as db:
        print(datetime.now().isoformat(timespec="seconds"), business_summary(db))

if __name__ == "__main__":
    try:
        import schedule
    except ImportError as exc:
        raise SystemExit("Install the optional dependency with: python -m pip install schedule") from exc
    schedule.every().day.at("18:00").do(print_report)
    print("Daily report scheduler started. Keep this process running.")
    while True:
        schedule.run_pending()
        time.sleep(30)
