from spendly.handlers.income.start import start_income_register
from spendly.handlers.income.amount import amount_income_register
from spendly.handlers.income.calender import calender_income_register
from spendly.handlers.income.time import time_income_register
from spendly.handlers.income.description import description_income_register
from spendly.handlers.income.confirm import confirm_income_register
from spendly.handlers.income.cancel import cancel_income_register
from spendly.handlers.income.category import category_income_register

def register(client):

    # Start income registration
    start_income_register(client)

    # Receive income amount
    amount_income_register(client)

    # Handle income calendar buttons
    calender_income_register(client)

    # Handle income time selection
    time_income_register(client)

    # Handle category selection
    category_income_register(client)

    # Receive income description and skip description handler
    description_income_register(client)

    # Income confirmation handler
    confirm_income_register(client)

    # Income cancellation handler
    cancel_income_register(client)