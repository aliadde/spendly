from . import start, navigation


def register_handlers(client):

    start.register(client)
    navigation.register(client)
