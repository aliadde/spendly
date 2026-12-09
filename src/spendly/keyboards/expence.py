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


def description_keyboard():
    return [
        [
            Button.inline(
                "⏭ بدون توضیحات",
                b"expense:skip_description",
            ),
        ],
        [
            Button.inline(
                "❌ لغو",
                b"expense:cancel",
            ),
        ],
    ]