from datetime import timedelta
from persiantools.jdatetime import JalaliDate
from persiantools import digits
from telethon import Button


MONTHS = [
    "فروردین", "اردیبهشت", "خرداد",
    "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر",
    "دی", "بهمن", "اسفند"
]


def get_month_days(year, month):
    first_day = JalaliDate(year, month, 1)

    if month == 12:
        next_month = JalaliDate(year + 1, 1, 1)
    else:
        next_month = JalaliDate(year, month + 1, 1)

    return (next_month - first_day).days


def build_calendar(year, month, today, prefix="cal"):
    first_day = JalaliDate(year, month, 1)
    days_count = get_month_days(year, month)

    buttons = []

    # Month navigation
    previous_month = month - 1
    previous_year = year

    if previous_month == 0:
        previous_month = 12
        previous_year -= 1

    next_month = month + 1
    next_year = year

    if next_month == 13:
        next_month = 1
        next_year += 1

    buttons.append([
        Button.inline("◀️", data=f"{prefix}:prev:{previous_year}:{previous_month}".encode()),
        Button.inline(
            f"{MONTHS[month - 1]} {digits.en_to_fa(str(year))}",
            data=f"{prefix}:noop".encode()
        ),
        Button.inline("▶️", data=f"{prefix}:next:{next_year}:{next_month}".encode())
    ])

    # Weekdays: Saturday to Friday
    buttons.append([
        Button.inline(day, data=f"{prefix}:noop".encode())
        for day in ["ش", "ی", "د", "س", "چ", "پ", "ج"]
    ])

    # Empty cells before the first day
    week = [
        Button.inline(" ", data=f"{prefix}:noop".encode())
        for _ in range(first_day.weekday())
    ]

    for day in range(1, days_count + 1):
        selected_date = JalaliDate(year, month, day)

        if selected_date > today:
            button = Button.inline("·", data=f"{prefix}:noop".encode())
        else:
            label = digits.en_to_fa(str(day))
            button = Button.inline(
                label,
                data=f"{prefix}:day:{year}:{month}:{day}".encode()
            )

        week.append(button)

        if len(week) == 7:
            buttons.append(week)
            week = []

    if week:
        week.extend([
            Button.inline(" ", data=f"{prefix}:noop".encode())
            for _ in range(7 - len(week))
        ])
        buttons.append(week)

    return buttons
