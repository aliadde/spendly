from telethon import Button


def description_keyboard(prefix="income"):
    return [
        [
            Button.inline(
                "⏭ بدون توضیحات",
                f"{prefix}:skip_description".encode(),
            ),
        ],
        [
            Button.inline(
                "❌ لغو",
                f"{prefix}:cancel".encode(),
            ),
        ],
    ]
