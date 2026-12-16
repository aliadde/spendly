from telethon import Button


def category_keyboard(categories):

    buttons = []

    for category in categories:
        buttons.append([
            Button.inline(
                category.name,
                data=f"category:{category.id}".encode()
            )
        ])

    return buttons