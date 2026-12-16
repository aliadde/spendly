from .keyboards import main_keyboard, back_keyboard


async def show_main_menu(event):

    await event.respond(
        "به spendly خوش آمدید\n"
        "درآمد و هزینه های خودتون رو میتونید توی این سیستم ثبت کنید. بعدن ازشون گزارش بگیرید.\n"
        "تاریخ های نمایشی به شمسی میباشد.\n",
        buttons=main_keyboard()
    )


async def show_expense_menu(event):

    await event.respond(
        "ثبت هزینه انتخاب شد.\n"
        "در این بخش می‌توانیم هزینه‌های خود را ثبت کنیم.",
        buttons=back_keyboard()
    )


async def show_income_menu(event):

    await event.respond(
        "ثبت درآمد انتخاب شد.\n"
        "در این بخش می‌توانیم درآمدهای خود را ثبت کنیم.",
        buttons=back_keyboard()
    )


async def show_reports_menu(event):

    await event.respond(
        "بخش گزارش‌ها انتخاب شد.",
        buttons=back_keyboard()
    )
