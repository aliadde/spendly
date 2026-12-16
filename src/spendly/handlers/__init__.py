from . import start, navigation, expense, income

def register_handlers(client):

    start.register(client)
    navigation.register(client)
    expense.register(client)
    income.register(client)