
# Temporary storage for user incomes

income_sessions = {}


def start_income(user_id):
    income_sessions[user_id] = {
        "step": "amount",
        "amount": None,
        "date": None,
        "time": None,
        "hour": None,
        "description": None
    }


def get_income(user_id):
    return income_sessions.get(user_id)


def update_income(user_id, key, value):
    if user_id in income_sessions:
        income_sessions[user_id][key] = value


def cancel_income(user_id):
    income_sessions.pop(user_id, None)


def finish_income(user_id):
    return income_sessions.pop(user_id, None)
