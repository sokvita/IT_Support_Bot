
import os
import logging
from datetime import datetime

from dotenv import load_dotenv

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ==========================================
# CONFIGURATION
# ==========================================

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "").strip()

if ADMIN_CHAT_ID:
    try:
        ADMIN_CHAT_ID = int(ADMIN_CHAT_ID)
    except ValueError:
        ADMIN_CHAT_ID = None
else:
    ADMIN_CHAT_ID = None


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)


# ==========================================
# MAIN MENU
# ==========================================

keyboard = [
    ["📶 Wi-Fi Problem", "💻 Computer Problem"],
    ["🖨 Printer Problem", "🌐 Network Problem"],
    ["🔧 Software Problem", "🎫 Create Ticket"],
    ["🆔 My Telegram ID", "👨‍💻 Contact IT"],
    ["ℹ️ Help"]
]

main_menu = ReplyKeyboardMarkup(
    keyboard,
    resize_keyboard=True
)


# ==========================================
# START
# ==========================================

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = update.effective_user

    await update.message.reply_text(
        f"👋 Hello {user.first_name}!\n\n"
        "WELCOME TO IT SUPPORT CENTER\n\n"
        "Please select your IT problem below.",
        reply_markup=main_menu
    )


# ==========================================
# HELP
# ==========================================

async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(
        "📌 IT SUPPORT HELP\n\n"
        "/start - Main Menu\n"
        "/help - Help Information\n"
        "/myid - Get Telegram ID\n"
        "/cancel - Cancel Ticket"
    )


# ==========================================
# GET TELEGRAM ID
# ==========================================

async def myid(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user_id = update.effective_user.id

    await update.message.reply_text(
        f"🆔 Your Telegram ID:\n\n{user_id}\n\n"
        "Copy this number into your .env file."
    )


# ==========================================
# CANCEL TICKET
# ==========================================

async def cancel(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    context.user_data.clear()

    await update.message.reply_text(
        "❌ Request cancelled.",
        reply_markup=main_menu
    )


# ==========================================
# CREATE TICKET
# ==========================================

async def create_ticket(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    context.user_data["ticket_step"] = "name"

    await update.message.reply_text(
        "🎫 CREATE IT SUPPORT TICKET\n\n"
        "Please enter your full name.\n\n"
        "Type /cancel to cancel."
    )


# ==========================================
# TICKET PROCESS
# ==========================================

async def ticket_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    step = context.user_data.get("ticket_step")

    if not step:
        return False

    message = update.message.text
    user = update.effective_user

    if step == "name":

        context.user_data["ticket_name"] = message
        context.user_data["ticket_step"] = "department"

        await update.message.reply_text(
            "Please enter your department:"
        )

    elif step == "department":

        context.user_data["ticket_department"] = message
        context.user_data["ticket_step"] = "problem"

        await update.message.reply_text(
            "Please describe your IT problem:"
        )

    elif step == "problem":

        name = context.user_data.get("ticket_name")
        department = context.user_data.get("ticket_department")

        ticket_id = datetime.now().strftime(
            "IT%Y%m%d%H%M%S"
        )

        report = (
            "🎫 NEW IT SUPPORT TICKET\n\n"
            f"Ticket ID: {ticket_id}\n"
            f"Name: {name}\n"
            f"Department: {department}\n"
            f"Problem: {message}\n\n"
            f"Telegram Name: {user.full_name}\n"
            f"Telegram ID: {user.id}"
        )

        # Send notification to administrator

        if ADMIN_CHAT_ID:

            try:
                await context.bot.send_message(
                    chat_id=ADMIN_CHAT_ID,
                    text=report
                )

            except Exception:
                logger.exception(
                    "Admin notification failed"
                )

                await update.message.reply_text(
                    "⚠️ Ticket created, but admin notification failed. "
                    "Please check the admin Chat ID and permissions."
                )

        else:

            await update.message.reply_text(
                "⚠️ Admin Chat ID is not configured."
            )

        await update.message.reply_text(
            "✅ TICKET SUBMITTED\n\n"
            f"Ticket ID: {ticket_id}\n\n"
            "Thank you for contacting IT Support.",
            reply_markup=main_menu
        )

        context.user_data.clear()

    return True


# ==========================================
# MESSAGE HANDLER
# ==========================================

async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = update.message.text

    # Process ticket first
    if await ticket_handler(update, context):
        return

    # Wi-Fi
    if message == "📶 Wi-Fi Problem":

        answer = (
            "📶 WI-FI SUPPORT\n\n"
            "1. Check Wi-Fi is enabled.\n"
            "2. Check Wi-Fi password.\n"
            "3. Restart your router.\n"
            "4. Restart your computer.\n"
            "5. Check your IP address.\n\n"
            "Contact IT if the issue continues."
        )

    # Computer
    elif message == "💻 Computer Problem":

        answer = (
            "💻 COMPUTER SUPPORT\n\n"
            "1. Check power cable.\n"
            "2. Restart your computer.\n"
            "3. Check Windows Update.\n"
            "4. Check disk space.\n"
            "5. Contact IT Support."
        )

    # Printer
    elif message == "🖨 Printer Problem":

        answer = (
            "🖨 PRINTER SUPPORT\n\n"
            "1. Check printer power.\n"
            "2. Check paper and ink.\n"
            "3. Check USB or Wi-Fi.\n"
            "4. Check printer queue.\n"
            "5. Restart the printer."
        )

    # Network
    elif message == "🌐 Network Problem":

        answer = (
            "🌐 NETWORK SUPPORT\n\n"
            "1. Check network cable.\n"
            "2. Check router connection.\n"
            "3. Check IP address.\n"
            "4. Check DNS settings.\n"
            "5. Contact Network Administrator."
        )

    # Software
    elif message == "🔧 Software Problem":

        answer = (
            "🔧 SOFTWARE SUPPORT\n\n"
            "1. Restart the application.\n"
            "2. Check software updates.\n"
            "3. Check application permissions.\n"
            "4. Restart your computer.\n"
            "5. Contact IT Support."
        )

    # Ticket
    elif message == "🎫 Create Ticket":

        await create_ticket(update, context)
        return

    # Telegram ID
    elif message == "🆔 My Telegram ID":

        await myid(update, context)
        return

    # Contact
    elif message == "👨‍💻 Contact IT":

        answer = (
            "👨‍💻 CONTACT IT SUPPORT\n\n"
            "Please create a ticket to report your problem.\n\n"
            "Our IT team can review your request."
        )

    # Help
    elif message == "ℹ️ Help":

        await help_command(update, context)
        return

    else:

        answer = (
            "❓ Sorry, I don't understand.\n\n"
            "Please choose an option from the menu."
        )

    await update.message.reply_text(
        answer,
        reply_markup=main_menu
    )


# ==========================================
# ERROR HANDLER
# ==========================================

async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
):

    logger.error(
        "Bot error: %s",
        context.error
    )


# ==========================================
# MAIN
# ==========================================

def main():

    if not TOKEN:
        raise ValueError(
            "Missing TELEGRAM_BOT_TOKEN in .env"
        )

    if not ADMIN_CHAT_ID:
        print(
            "WARNING: ADMIN_CHAT_ID is missing or invalid."
        )

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("cancel", cancel))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    app.add_error_handler(error_handler)

    print("================================")
    print(" IT SUPPORT TELEGRAM BOT")
    print(" Bot is running successfully!")
    print("================================")

    app.run_polling()


if __name__ == "__main__":
    main()
