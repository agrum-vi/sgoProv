import time
import logging
import requests
from datetime import datetime

# === НАСТРОЙКИ ===
URL = "https://sgo.edu-ri.ru/authorize/sso/choose-role?provider=2"
CHECK_INTERVAL = 60  # секунд
TIMEOUT = 10  # секунд
LOG_FILE = "monitor.log"

# === TELEGRAM ===
TG_BOT_TOKEN = "YOUR_BOT_TOKEN"
TG_CHAT_ID = "YOUR_CHAT_ID"
TG_API = f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendMessage"

# === ЛОГИРОВАНИЕ ===
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

is_down = False


def send_telegram(text):
    try:
        requests.post(
            TG_API,
            json={"chat_id": TG_CHAT_ID, "text": text},
            timeout=5,
        )
    except Exception as e:
        logging.error(f"Ошибка отправки в Telegram: {e}")


def check_site():
    try:
        r = requests.get(URL, timeout=TIMEOUT)
        return r.status_code == 200
    except Exception:
        return False


def main():
    global is_down
    logging.info("Мониторинг запущен")

    while True:
        online = check_site()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if online:
            if is_down:
                msg = f"✅ Восстановлено в {now}\nСайт: {URL}"
                logging.info("Сайт восстановлен")
                send_telegram(msg)
                is_down = False
            else:
                logging.info("Сайт доступен")
        else:
            if not is_down:
                msg = f"🚨 Сайт НЕДОСТУПЕН!\nВремя: {now}\nСайт: {URL}"
                logging.warning("Сайт недоступен")
                send_telegram(msg)
                is_down = True
            else:
                logging.warning("Сайт по-прежнему недоступен")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
