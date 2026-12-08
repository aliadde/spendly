from telethon import Button


def main_keyboard():

    return (
        (Button.text("ثبت هزینه"), Button.text("ثبت درآمد")),
        (Button.text("گزارش‌ها"),)
    )


def back_keyboard():

    return (
        (Button.text("بازگشت"),)
    )
