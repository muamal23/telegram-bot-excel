import os
import pandas as pd
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

# Read Excel file (placed next to this script)
EXCEL_PATH = os.getenv("EXCEL_PATH", "data.xlsx")

def load_df():
    try:
        return pd.read_excel(EXCEL_PATH)
    except Exception as e:
        print("Error loading Excel:", e)
        return None

df = load_df()

def search_database(query: str):
    if df is None:
        return None
    q = str(query).strip()
    # exact match (case-insensitive for name)
    exact = df[
        df['name'].astype(str).str.fullmatch(q, case=False, na=False) |
        df['phone'].astype(str).str.fullmatch(q, na=False)
    ]
    if not exact.empty:
        return exact.head(5)
    # partial match
    partial = df[
        df['name'].astype(str).str.contains(q, case=False, na=False) |
        df['phone'].astype(str).str.contains(q, na=False)
    ]
    return partial.head(5)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 أهلاً! أرسل الاسم أو رقم الهاتف للبحث في قاعدة البيانات (Excel).")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.message.text
    results = search_database(q)
    if results is None or results.empty:
        await update.message.reply_text("❌ ماكو نتيجة. جرّب اسم/رقم ثاني.")
        return
    lines = []
    for _, row in results.iterrows():
        name = row.get('name', '-')
        phone = row.get('phone', '-')
        address = row.get('address', '-')
        lines.append(f"الاسم: {name}\\nالرقم: {phone}\\nالعنوان: {address}")
    await update.message.reply_text("✅ النتائج:\\n\\n" + "\\n\\n".join(lines))

def main():
    token = os.environ.get("BOT_TOKEN")
    if not token:
        print("Error: BOT_TOKEN environment variable is not set.")
        return
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot is starting (polling)...")
    app.run_polling()

if __name__ == "__main__":
    main()
