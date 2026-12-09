from . import start, navigation, expense

def register_handlers(client):

    start.register(client)
    navigation.register(client)
    expense.register(client)
