
# Temporary storage for user expenses

expense_sessions = {}


def start_expense(user_id):

    expense_sessions[user_id] = {
        "step": "amount",
        "amount": None,
        "date": None,
        "time": None,
        "hour": None,
        "description": None
    }


def get_expense(user_id):

    return expense_sessions.get(user_id)


def update_expense(user_id, key, value):

    """_summary_
    """    
    if user_id in expense_sessions:
        expense_sessions[user_id][key] = value


def cancel_expense(user_id):

    expense_sessions.pop(user_id, None)


def finish_expense(user_id):

    return expense_sessions.pop(user_id, None)
