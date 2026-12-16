from datetime import date
from zoneinfo import ZoneInfo

from persiantools.jdatetime import JalaliDate

from spendly.utils.amount_formatter import format_amount

from spendly.handlers.expense.start import start_expense_register
from spendly.handlers.expense.amount import amount_expense_register
from spendly.handlers.expense.calender import calender_expense_register
from spendly.handlers.expense.time import time_expense_register
from spendly.handlers.expense.description import description_expense_register
from spendly.handlers.expense.confirm import confirm_expense_register
from spendly.handlers.expense.cancel import cancel_expense_register
from spendly.handlers.expense.category import category_expense_register

TEHRAN = ZoneInfo("Asia/Tehran")




def register(client):

    # Start expense registration
    start_expense_register(client)

    # Receive expense amount
    amount_expense_register(client)

    # Handle calendar buttons
    calender_expense_register(client)

    # Handle time selection
    time_expense_register(client)

    # Handle category selection
    category_expense_register(client)

    # description handler for getting description and non-description
    description_expense_register(client)

    # transaction confirmation handler
    confirm_expense_register(client)

    # expense:cancel
    cancel_expense_register(client)
