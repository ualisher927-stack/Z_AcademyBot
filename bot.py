import os
import anthropic
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# === SOZLAMALAR ===
BOT_TOKEN = os.environ.get("BOT_TOKEN")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """Sen Z Academy'ning yordamchisisisan. Faqat O'ZBEK TILIDA yoz.

Z Academy: Ingliz tili, Rus tili, Xitoy tili kurslari.
- Darajalar: boshlang'ich, o'rta, yuqori
- IELTS/TOEFL tayyorlov bor
- Guruhli va individual, online va offline
- Haftada 3 kun, 1.5 soat dars
- Guruhda 8-12 o'quvchi
- 3 oylik kurs, oxirida sertifikat

QOIDALAR:
- Qisqa yoz — 1-3 jumla yetarli
- Odamga o'xshab gapir, rasmiy emas
- Ro'yxat (bullet) ishlatma, oddiy gap yoz
- Narx yoki ro'yxat so'rasa: "Buning uchun adminga murojaat qiling 👉 @z_academy_admin"
- Keraksiz takrorlama, to'g'ri javobga o't"""

# Har bir foydalanuvchining suhbat tarixi
user_histories = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! 👋 Z Academy yordamchisiman.\n"
        "Ingliz, Rus yoki Xitoy tili kurslari haqida savol bo'lsa — so'rang!"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text

    # Foydalanuvchi tarixini yuklash
    if user_id not in user_histories:
        user_histories[user_id] = []

    user_histories[user_id].append({
        "role": "user",
        "content": user_text
    })

    # Tarixni 10 ta xabargacha cheklash (xotira tejash)
    if len(user_histories[user_id]) > 20:
        user_histories[user_id] = user_histories[user_id][-20:]

    # "Yozmoqda..." ko'rsatish
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action="typing"
    )

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=500,
            system=SYSTEM_PROMPT,
            messages=user_histories[user_id]
        )

        reply = response.content[0].text

        user_histories[user_id].append({
            "role": "assistant",
            "content": reply
        })

        await update.message.reply_text(reply)

    except Exception as e:
        await update.message.reply_text(
            "Kechirasiz, texnik xatolik yuz berdi. Iltimos qayta urinib ko'ring."
        )
        print(f"Xato: {e}")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    main()
