from telethon import events

from ..menus import (
    show_main_menu,
    show_expense_menu,
    show_income_menu,
    show_reports_menu
)


def register(client):

    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^ثبت هزینه$"
    ))
    async def expense_handler(event):

        await show_expense_menu(event)


    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^ثبت درآمد$"
    ))
    async def income_handler(event):

        await show_income_menu(event)


    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^گزارش‌ها$"
    ))
    async def reports_handler(event):

        await show_reports_menu(event)


    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^بازگشت$"
    ))
    async def back_handler(event):

        await show_main_menu(event)
