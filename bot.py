import logging
import os
from threading import Thread
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, CallbackQueryHandler
from telegram.error import NetworkError

# 1. Configure Logging
# This helps you see errors and info in your console while the bot runs.
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# --- FLASK SERVER FOR RENDER (KEEP ALIVE) ---
app = Flask('')

@app.route('/')
def home():
    return "Bot is running!"

def run_http():
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 8080)))

def keep_alive():
    t = Thread(target=run_http)
    t.start()
# ---------------------------------------------

# 2. Define Command Handlers
# This function runs when a user sends /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_first_name = update.effective_user.first_name
    
    # Yahan apni website ka link dalein
    website_url = "http://ccox.network/"
    

    # Buttons create kar rahe hain
    keyboard = [
        [
            InlineKeyboardButton("🌐 Visit Website", url=website_url),
            InlineKeyboardButton("⚠️ Account Issue", callback_data="issue")
        ],
        [
            InlineKeyboardButton("📞 Talk to Support", callback_data="support")
        ],
        [
            # Website browser mein open hogi (HTTP links Telegram WebApp mein nahi chalte)
            InlineKeyboardButton("📱 Open App", url=website_url)
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=f"Hello {user_first_name}! Welcome to CCOX Bot.\nPlease select an option below:",
        reply_markup=reply_markup
    )

# Ye function tab chalega jab koi button dabayega (Issue ya Support)
async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer() # Click ko confirm karna zaroori hai

    if query.data == "issue":
        # Sub-menu for Account Issues
        keyboard = [
            [InlineKeyboardButton("🔑 Website Password", callback_data="issue_pass")],
            [InlineKeyboardButton("🆔 KYC Verification", callback_data="issue_kyc")],
            [InlineKeyboardButton("🔓 Login Issue", callback_data="issue_login")],
            [InlineKeyboardButton("🔄 Change Password", callback_data="issue_change")],
            [InlineKeyboardButton("🔙 Back to Main Menu", callback_data="main_menu")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Edit message to show sub-menu
        await query.edit_message_text(
            text="Please select the type of issue:",
            reply_markup=reply_markup
        )

    elif query.data == "support":
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Please contact support via email: officialccox@gmail.com\n\n⚠️ Important: Send the email from the address linked to your CCOX account.\nDescribe your issue in detail.\nYou will receive a reply within 24 hours.")

    # Sub-menu Responses
    elif query.data == "issue_pass":
        await context.bot.send_message(chat_id=update.effective_chat.id, text="To reset your website password, click on 'Forgot Password' on the login page.")
    elif query.data == "issue_kyc":
        # KYC Sub-menu
        keyboard = [
            [InlineKeyboardButton("✅ Already Applied", callback_data="kyc_applied")],
            [InlineKeyboardButton("🆕 Need to Apply", callback_data="kyc_new")],
            [InlineKeyboardButton("🔙 Back", callback_data="issue")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            text="Did you already apply for KYC or do you want to apply?",
            reply_markup=reply_markup
        )
    elif query.data == "kyc_applied":
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Please share your documents here.")
    elif query.data == "kyc_new":
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Please login for 30 days and mine to claim 50 coin reward.\nThen apply for KYC.\nNote: Your 30 locked balance coins will be deducted.")
    elif query.data == "issue_login":
        await context.bot.send_message(chat_id=update.effective_chat.id, text="If you are facing login issues, please clear your browser history and try again.\n\nIf still not solved, try another browser.\nIf the issue persists, contact support at: officialccox@gmail.com")
    elif query.data == "issue_change":
        await context.bot.send_message(chat_id=update.effective_chat.id, text="To recover your account or change password, please email: officialccox@gmail.com\n\nAttach proof of ownership.\nWe will verify and help you recover your account.")

    # Back Button Logic
    elif query.data == "main_menu":
        # Re-create main menu
        website_url = "http://ccox.network/"
        keyboard = [
            [
                InlineKeyboardButton("🌐 Visit Website", url=website_url),
                InlineKeyboardButton("⚠️ Account Issue", callback_data="issue")
            ],
            [
                InlineKeyboardButton("📞 Talk to Support", callback_data="support")
            ],
            [
                InlineKeyboardButton("📱 Open App", url=website_url)
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            text="Welcome back to CCOX Bot.\nPlease select an option below:",
            reply_markup=reply_markup
        )

# 3. Main Application Logic
if __name__ == '__main__':
    # REPLACE THE TEXT BELOW WITH YOUR NEW TOKEN FROM BOTFATHER
    TOKEN = "8237933928:AAFn1MgnImo5b57mGvVataK154KucD1DRqA"
    
    # Start the fake website server in background
    keep_alive()
    
    # Build the application
    application = ApplicationBuilder().token(TOKEN).build()
    
    # Register the commands
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CallbackQueryHandler(button_click))
    
    # Run the bot
    print("Bot is polling...")
    try:
        application.run_polling()
    except NetworkError:
        print("\n❌ CONNECTION ERROR: Cannot connect to Telegram.")
        print("Please check your internet connection.")
        print("If Telegram is blocked in your country, please turn on a VPN.\n")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
