import logging
import pandas as pd
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# --- Configuration (ဒီနေရာတွေကို ပြင်ပေးပါ) ---
# ၁။ ဒီနေရာမှာ သင့်ရဲ့ Telegram Bot Token ကိုထည့်ပါ။
TELEGRAM_TOKEN = "8440938091:AAGdZE1uQ_YkaaP1Do0q6Q4J1LcfbHzeMxs" # <--- သင့် BOT TOKEN ကို ဒီမှာထည့်ပါ

# ၂။ ဒီနေရာမှာ အဆင့်(၁)က ရလာတဲ့ သင့် User ID ဂဏန်းကို ထည့်ပါ။
DEVELOPER_CHAT_ID = 5605920772 # <--- သင့် TELEGRAM USER ID ကို ဒီမှာထည့်ပါ

# Dictionary CSV file ၏ နာမည်
CSV_FILE = "zomi_myanmar_dict.csv"

# --- Logging Setup (for debugging) ---
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- Data Loading ---
try:
    df_dict = pd.read_csv(CSV_FILE)
    df_dict['Zomi_Word_Lower'] = df_dict['Zomi_Word'].str.lower()
    logger.info(f"'{CSV_FILE}' ကို အောင်မြင်စွာ ဖတ်ပြီးပါပြီ။ စကားလုံးပေါင်း {len(df_dict)} လုံး ရှိပါတယ်။")
except FileNotFoundError:
    logger.error(f"Error: '{CSV_FILE}' ကို ရှာမတွေ့ပါ!")
    df_dict = None

# --- Bot Command Handlers ---
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """User က /start လို့ရိုက်ရင် ဒီ function အလုပ်လုပ်မယ်။"""
    user = update.effective_user
    welcome_message = (
        f"👋 မင်္ဂလာပါ {user.first_name}!\n\n"
        "Zomi-Myanmar Mini Dictionary Bot မှ ကြိုဆိုပါတယ်။\n\n"
        "Zomi စကားလုံး တစ်လုံးကို ရိုက်ထည့်ပြီး မြန်မာလို အဓိပ္ပာယ်ကို ရှာဖွေနိုင်ပါတယ်။\n\n"
        "စကားလုံးအသစ် ထည့်သွင်းလိုပါက `/add ZomiWord - MyanmarMeaning` ပုံစံဖြင့် အကြံပြုနိုင်ပါတယ်။"
    )
    await update.message.reply_text(welcome_message, parse_mode='Markdown')

async def add_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """User က စကားလုံးအသစ်ထည့်ဖို့ ကြိုးစားရင် ဒီ function အလုပ်လုပ်မယ်။"""
    user = update.effective_user
    suggestion_text = " ".join(context.args)

    if not suggestion_text:
        await update.message.reply_text(
            "အသုံးပြုပုံ မှားယွင်းနေပါတယ်။\n\n"
            "ဥပမာ: `/add Lungdam - ကျေးဇူးတင်သည်`"
        )
        return
    
    try:
        forward_message = (
            f"📝 စကားလုံးအသစ် အကြံပြုချက်!\n\n"
            f"User: {user.first_name} (@{user.username or 'N/A'})\n"
            f"Suggestion: `{suggestion_text}`"
        )
        await context.bot.send_message(
            chat_id=DEVELOPER_CHAT_ID,
            text=forward_message,
            parse_mode='Markdown'
        )
        await update.message.reply_text("✅ သင့်အကြံပြုချက်ကို လက်ခံရရှိပါတယ်။ စီစစ်ပြီး မကြာမီ ထည့်သွင်းပေးပါ့မယ်။ ကျေးဇူးတင်ပါတယ်။")
    except Exception as e:
        logger.error(f"Developer ဆီ message ပို့မရပါ: {e}")
        await update.message.reply_text("❌ အမှားအယွင်းတစ်ခု ဖြစ်ပွားနေပါတယ်။")

async def translate_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """User က စာရိုက်ထည့်တိုင်း ဒီ function အလုပ်လုပ်မယ်။"""
    if df_dict is None:
        await update.message.reply_text("❌ Dictionary data ဖိုင်ကို ဖတ်လို့မရပါ။")
        return

    user_text = update.message.text.strip().lower()
    result = df_dict[df_dict['Zomi_Word_Lower'] == user_text]

    if not result.empty:
        zomi_word = result.iloc[0]['Zomi_Word']
        myanmar_meaning = result.iloc[0]['Myanmar_Meaning']
        reply = f"📖 **{zomi_word}**\n\n➡️ {myanmar_meaning}"
    else:
        reply = f"🤔 '{update.message.text}' ကို အဘိဓာန်ထဲမှာ ရှာမတွေ့ပါဘူး။\n\n`/add` command ကိုသုံးပြီး အကြံပြုနိုင်ပါတယ်။"

    await update.message.reply_text(reply, parse_mode='Markdown')

def main():
    """Bot ကို စတင်အလုပ်လုပ်စေမယ့် Main Function"""
    logger.info("Bot is starting...")
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Command Handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("add", add_command))

    # Message Handler
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, translate_message))

    # Bot ကို စတင် Run ပါ
    application.run_polling()

if __name__ == '__main__':
    main()
