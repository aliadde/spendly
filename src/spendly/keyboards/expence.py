from telethon import Button


def confirm_expense_keyboard():
    return [
        [
            Button.inline("✅ تأیید و ثبت هزینه", b"expense:confirm"),
        ],
        [
            Button.inline("❌ لغو ثبت هزینه", b"expense:cancel"),
        ],
    ]


def description_keyboard(prefix="expense"):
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
