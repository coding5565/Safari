# Olimpiada Management System

Telegram bot orqali olimpiadalarni boshqarish tizimi.

## Imkoniyatlar
- Foydalanuvchilarni ro'yxatga olish.
- Fanlar va toifalar bo'yicha olimpiadalar.
- Admin paneli orqali ishtirokchilarni boshqarish.
- Obunani tekshirish (Middleware).
- Ma'lumotlarni Excel formatida yuklab olish.

## Texnologiyalar
- **Python 3.x**
- **Aiogram 3.x** (Telegram Bot API)
- **Aiosqlite** (Ma'lumotlar bazasi)
- **Openpyxl** (Excel bilan ishlash)

## O'rnatish va ishga tushirish

1. Loyihani yuklab oling:
   ```bash
   git clone https://github.com/[your-username]/Olimpiada-Management-System.git
   cd Olimpiada-Management-System
   ```

2. Virtual muhit yarating (tavsiya etiladi):
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   venv\Scripts\activate     # Windows
   ```

3. Kutubxonalarni o'rnating:
   ```bash
   pip install -r requirements.txt
   ```

4. `.env` faylini yarating va bot tokenini yozing:
   ```env
   BOT_TOKEN=Sizning_Tokeningiz
   ADMIN_ID=Sizning_ID_ingiz
   ```

5. Botni ishga tushiring:
   ```bash
   python main.py
   ```

## Muallif
[Sizning Ismingiz]
