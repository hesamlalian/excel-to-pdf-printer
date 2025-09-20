import os
import sys
import logging
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A5
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
import arabic_reshaper
from bidi.algorithm import get_display

# ========== تنظیمات ==========
EXCEL_FILE = "data.xlsx"
OUTPUT_PDF = "output.pdf"
FONT_FILE = "IRANSansWeb.ttf"
FONT_NAME = "IRANSansWeb"

# ========== لاگر ==========
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s",
    handlers=[
        logging.FileHandler("error.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)

def fix_farsi(text):
    """اتصال حروف فارسی و راست‌چین کردن."""
    if pd.isna(text):
        return ""
    s = str(text)
    reshaped = arabic_reshaper.reshape(s)
    bidi_text = get_display(reshaped)
    return bidi_text

# بررسی فونت
if not os.path.exists(FONT_FILE):
    logging.error(f"فونت {FONT_FILE} یافت نشد. خروج.")
    sys.exit(1)

pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_FILE))

# خواندن اکسل
try:
    df = pd.read_excel(EXCEL_FILE)
    logging.info(f"فایل اکسل خوانده شد — {len(df)} ردیف")
except Exception:
    logging.exception("خطا در خواندن فایل اکسل")
    sys.exit(1)

# ایجاد PDF
c = canvas.Canvas(OUTPUT_PDF, pagesize=A5)
width, height = A5

for index, row in df.iterrows():
    # ساختن متن ترکیبی از کل ستون‌ها
    row_text = " | ".join([f"{col}: {row[col]}" for col in df.columns])
    row_text = fix_farsi(row_text)

    # انتخاب فونت بزرگ برای واترمارک
    c.setFont(FONT_NAME, 22)
    c.setFillGray(0.7, 0.3)  # خاکستری کم‌رنگ با شفافیت

    # انتقال مبدا به وسط صفحه
    c.saveState()
    c.translate(width / 2, height / 2)

    # چرخش متن (مثلاً 45 درجه)
    c.rotate(45)

    # رسم متن در مرکز
    c.drawCentredString(0, 0, row_text)

    c.restoreState()
    c.showPage()

# ذخیره نهایی
c.save()
logging.info(f"PDF ساخته شد: {OUTPUT_PDF}")
