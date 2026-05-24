"""
بوت مراقبة الأسهم - يراقب الأسعار ويرسل تنبيهات على تيليجرام
"""

import os
import time
import requests
from datetime import datetime

# ============ الإعدادات ============
# تُقرأ من متغيرات البيئة في Render (آمن)
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "")
CHAT_ID = os.environ.get("CHAT_ID", "")

# ============ الأسهم المراقبة ============
# عدّل هذي القائمة لإضافة أو حذف الأسهم
# threshold = نسبة التغير اللي تستحق التنبيه (٪)
WATCHED_STOCKS = [
    {"symbol": "AAPL",    "name": "Apple",    "threshold": 1.0},
    {"symbol": "NVDA",    "name": "NVIDIA",   "threshold": 1.5},
    {"symbol": "TSLA",    "name": "Tesla",    "threshold": 2.0},
    {"symbol": "MSFT",    "name": "Microsoft","threshold": 1.0},
    {"symbol": "2222.SR", "name": "أرامكو",   "threshold": 1.0},
    {"symbol": "1120.SR", "name": "الراجحي",  "threshold": 1.0},
]

# فترة الفحص (بالثواني) - 60 = كل دقيقة
CHECK_INTERVAL = 60

# تخزين آخر سعر معروف لكل سهم
last_prices = {}


def send_telegram(message):
    """إرسال رسالة على تيليجرام"""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        requests.post(url, data={
            "chat_id": CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        }, timeout=10)
    except Exception as e:
        print(f"خطأ في الإرسال: {e}")


def fetch_stock_price(symbol):
    """جلب سعر السهم من Yahoo Finance"""
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=5d"
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers=headers, timeout=10)
        data = res.json()
        meta = data["chart"]["result"][0]["meta"]
        return {
            "price": meta.get("regularMarketPrice"),
            "currency": meta.get("currency", ""),
            "prev_close": meta.get("chartPreviousClose"),
        }
    except Exception as e:
        print(f"خطأ في جلب {symbol}: {e}")
        return None


def check_stock(stock):
    """فحص سهم واحد ومقارنته بآخر سعر"""
    data = fetch_stock_price(stock["symbol"])
    if not data or not data["price"]:
        return

    current = data["price"]
    symbol = stock["symbol"]

    # أول قراءة - فقط احفظ
    if symbol not in last_prices:
        last_prices[symbol] = current
        print(f"📊 أول قراءة لـ {symbol}: {current}")
        return

    # احسب التغير
    old = last_prices[symbol]
    diff = current - old
    diff_pct = (diff / old) * 100

    # تحقق من تجاوز الحد
    if abs(diff_pct) >= stock["threshold"]:
        arrow = "🟢▲" if diff > 0 else "🔴▼"
        action = "ارتفع" if diff > 0 else "انخفض"
        now = datetime.now().strftime("%H:%M:%S")

        message = (
            f"{arrow} <b>تنبيه: {stock['name']} ({symbol})</b>\n\n"
            f"{action} من <b>{old:.2f}</b> إلى <b>{current:.2f} {data['currency']}</b>\n"
            f"التغير: {'+' if diff > 0 else ''}{diff:.2f} ({diff_pct:+.2f}%)\n\n"
            f"⏰ {now}"
        )

        send_telegram(message)
        print(f"🚨 تنبيه: {symbol} تغير {diff_pct:+.2f}%")

        # حدّث السعر المحفوظ
        last_prices[symbol] = current
    else:
        print(f"  {symbol}: {current:.2f} (تغير {diff_pct:+.2f}%)")


def main():
    """الحلقة الرئيسية"""
    if not TELEGRAM_TOKEN or not CHAT_ID:
        print("❌ خطأ: متغيرات TELEGRAM_TOKEN أو CHAT_ID غير محددة")
        return

    # رسالة بدء التشغيل
    symbols_list = "\n".join([f"• {s['name']} ({s['symbol']}) - ±{s['threshold']}%" for s in WATCHED_STOCKS])
    send_telegram(
        f"🤖 <b>بوت الأسهم يعمل الآن</b>\n\n"
        f"📊 الأسهم المراقبة:\n{symbols_list}\n\n"
        f"⏱️ الفحص كل {CHECK_INTERVAL} ثانية"
    )

    print("🚀 البوت بدأ المراقبة...")

    while True:
        try:
            for stock in WATCHED_STOCKS:
                check_stock(stock)
                time.sleep(2)  # ثانيتين بين كل سهم لتجنب الحظر
            time.sleep(CHECK_INTERVAL)
        except Exception as e:
            print(f"خطأ: {e}")
            time.sleep(30)


if __name__ == "__main__":
    main()
