# بوت تيليجرام لمراقبة الأسهم

## الإعداد:

1. عدّل قائمة `WATCHED_STOCKS` في `main.py` لإضافة الأسهم
2. ارفع المجلد على GitHub
3. اربطه بـ Render.com كـ Background Worker
4. أضف متغيرين بيئة:
   - TELEGRAM_TOKEN
   - CHAT_ID

## ملاحظات:

- ينبهك فقط عند التغيرات اللي تتجاوز الـ threshold
- يفحص الأسعار كل دقيقة (يمكن تعديلها من CHECK_INTERVAL)
- مجاني بالكامل على Render
