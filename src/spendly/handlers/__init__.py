from . import start, navigation, expense, income, category

def register_handlers(client):

    start.register(client)
    category.category_register(client=client)
    navigation.register(client)
    expense.register(client)
    income.register(client)