from telethon import events

from ..menus import show_main_menu


def register(client):

    @client.on(events.NewMessage(
        incoming=True,
        pattern=r"^/start$"
    ))
    async def start_handler(event):

        await show_main_menu(event)
