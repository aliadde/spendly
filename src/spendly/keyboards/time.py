from telethon import Button
from persiantools import digits


def build_hour_keyboard(prefix="time"):
    buttons = []

    for row_start in range(0, 24, 4):
        row = []

        for hour in range(row_start, row_start + 4):
            label = digits.en_to_fa(f"{hour:02d}")
            row.append(
                Button.inline(
                    label,
                    data=f"{prefix}:hour:{hour}".encode()
                )
            )

        buttons.append(row)

    return buttons


def build_minute_keyboard(hour, prefix="time"):
    buttons = []

    for row_start in range(0, 60, 6):
        row = []

        for minute in range(row_start, row_start + 6):
            label = digits.en_to_fa(f"{minute:02d}")
            row.append(
                Button.inline(
                    label,
                    data=f"{prefix}:minute:{hour}:{minute}".encode()
                )
            )

        buttons.append(row)

    buttons.append([
        Button.inline(
            "↩️ بازگشت به انتخاب ساعت",
            data=f"{prefix}:back".encode()
        )
    ])

    return buttons
