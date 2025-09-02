import logging
import pandas as pd
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# --- Configuration ---
# ဒီနေရာမှာ သင့်ရဲ့ Telegram Bot Token ကိုထည့်ပါ။
TELEGRAM_TOKEN = "8440938091:AAGdZE1uQ_YkaaP1Do0q6Q4J1LcfbHzeMxs"
# Dictionary CSV file ၏ နာမည်
CSV_FILE = "zomi_myanmar_dict.csv"

# --- Logging Setup (for debugging) ---
# Bot မှာ error တက်ရင် သိနိုင်အောင် logging ကို 설정လုပ်ထားတာပါ။
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- Data Loading ---
# CSV file ကို ဖတ်ပြီး data ကို global variable အဖြစ် ကြေညာထားခြင်း
try:
    df_dict = pd.read_csv(CSV_FILE)
    # Search လုပ်ရတာမြန်အောင် Zomi စကားလုံးတွေကို အားလုံးစာလုံးအသေး (lowercase) ပြောင်းထားမယ်။
    df_dict['Zomi_Word_Lower'] = df_dict['Zomi_Word'].str.lower()
    logger.info(f"'{CSV_FILE}' ကို အောင်မြင်စွာ ဖတ်ပြီးပါပြီ။ စကားလုံးပေါင်း {len(df_dict)} လုံး ရှိပါတယ်။")
except FileNotFoundError:
    logger.error(f"Error: '{CSV_FILE}' ကို ရှာမတွေ့ပါ! bot.py နဲ့ တစ်နေရာတည်းမှာ ရှိရဲ့လား စစ်ဆေးပါ။")
    df_dict = None # data မရှိရင် None လို့ သတ်မှတ်လိုက်မယ်။

# --- Bot Command Handlers ---

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """User က /start လို့ရိုက်ရင် ဒီ function အလုပ်လုပ်မယ်။"""
    user = update.effective_user
    welcome_message = (
        f"👋 မင်္ဂလာပါ {user.first_name}!\n\n"
        "Zomi-Myanmar Mini Dictionary Bot မှ ကြိုဆိုပါတယ်။\n\n"
        "Zomi စကားလုံး တစ်လုံးကို ရိုက်ထည့်ပြီး မြန်မာလို အဓိပ္ပာယ်ကို ရှာဖွေနိုင်ပါတယ်။\n\n"
        "ဥပမာ: `Inn`"
    )
    await update.message.reply_text(welcome_message, parse_mode='Markdown')

async def translate_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """User က စာရိုက်ထည့်တိုင်း ဒီ function အလုပ်လုပ်မယ်။"""
    if df_dict is None:
        await update.message.reply_text("❌ Dictionary data ဖိုင်ကို ဖတ်လို့မရသည့်အတွက် အဆင်မပြေမှုများ ဖြစ်ပေါ်နေပါသည်။")
        return

    # User ရိုက်လိုက်တဲ့ စာကို ဖတ်ပြီး ရှေ့နောက် space တွေ ရှင်းထုတ်၊ စာလုံးအသေးပြောင်း
    user_text = update.message.text.strip().lower()

    # DataFrame ထဲမှာ user ရိုက်လိုက်တဲ့ စကားလုံးနဲ့ ကိုက်ညီတာကို ရှာမယ်။
    result = df_dict[df_dict['Zomi_Word_Lower'] == user_text]

    if not result.empty:
        # အကယ်၍ ရှာလို့တွေ့ရင်
        zomi_word = result.iloc[0]['Zomi_Word']
        myanmar_meaning = result.iloc[0]['Myanmar_Meaning']
        
        reply = f"📖 **{zomi_word}**\n\n➡️ {myanmar_meaning}"
        
    else:
        # အကယ်၍ ရှာမတွေ့ရင်
        reply = f"🤔 '{update.message.text}' ဆိုတဲ့ စကားလုံးကို အဘိဓာန်ထဲမှာ ရှာမတွေ့ပါဘူး။\n\nစာလုံးပေါင်း မှန်မမှန် စစ်ဆေးကြည့်ပါ။"

    await update.message.reply_text(reply, parse_mode='Markdown')


def main():
    """Bot ကို စတင်အလုပ်လုပ်စေမယ့် Main Function"""
    logger.info("Bot is starting...")

    # Application ကိုတည်ဆောက်ပြီး သင့် Bot Token ကိုထည့်ပါ
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Commands တွေကို သတ်မှတ်ခြင်း
    # /start လို့ရိုက်ရင် start_command function ကို ခေါ်မယ်
    application.add_handler(CommandHandler("start", start_command))

    # Command မဟုတ်တဲ့ သာမန်စာတွေကို လက်ခံရရင် translate_message function ကို ခေါ်မယ်
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, translate_message))

    # Bot ကို စတင် Run ပါ
    application.run_polling()
    logger.info("Bot has stopped.")


if __name__ == '__main__':
    main()