import os
import dotenv
from telethon import TelegramClient, events, Button

# environment loading
dotenv.load_dotenv()

TOKEN = os.getenv("TOKEN")
API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")

# session creation
client = TelegramClient(
    "spendly_session",
    API_ID,
    API_HASH
)


# main menu
async def show_main_menu(event):

    buttons = (
        (Button.text("ثبت هزینه"), Button.text("ثبت درآمد")),
        (Button.text("گزارش‌ها"),)
    )

    await event.respond(
        "به بات  Spendly! خوش آمدید\n"
        "اینجا میتونید هزینه و درآمد خود را مدیریت کنید و بررسی کنید.",
        buttons=buttons
    )


# expense menu
async def show_expense_menu(event):

    buttons = (
        (Button.text("بازگشت"),)
    )

    await event.respond(
        "ثبت هزینه انتخاب شد.\n"
        "در این بخش می‌توانیم هزینه‌های خود را ثبت کنیم.",
        buttons=buttons
    )


# income menu
async def show_income_menu(event):

    buttons = (
        (Button.text("بازگشت"),)
    )

    await event.respond(
        "ثبت درآمد انتخاب شد.\n"
        "در این بخش می‌توانیم درآمدهای خود را ثبت کنیم.",
        buttons=buttons
    )


# reports menu
async def show_reports_menu(event):

    buttons = (
        (Button.text("بازگشت"),)
    )

    await event.respond(
        "بخش گزارش‌ها انتخاب شد.",
        buttons=buttons
    )


# start handler
@client.on(events.NewMessage(incoming=True, pattern="/start"))
async def start_handler(event):

    await show_main_menu(event)


# expense handler
@client.on(events.NewMessage(incoming=True, pattern="ثبت هزینه"))
async def expense_handler(event):

    await show_expense_menu(event)


# income handler
@client.on(events.NewMessage(incoming=True, pattern="ثبت درآمد"))
async def income_handler(event):

    await show_income_menu(event)


# reports handler
@client.on(events.NewMessage(incoming=True, pattern="گزارش‌ها"))
async def reports_handler(event):

    await show_reports_menu(event)


# back handler
@client.on(events.NewMessage(incoming=True, pattern="بازگشت"))
async def back_handler(event):

    await show_main_menu(event)


async def main():

    await client.start(bot_token=TOKEN)

    print("Spendly bot is running!")

    await client.run_until_disconnected()


with client:
    client.loop.run_until_complete(main())
