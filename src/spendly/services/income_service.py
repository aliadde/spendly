
from spendly.infrastructure.session_storage import (
    get_session,
    set_session,
    update_session,
    delete_session,
    pop_session,
)


# Income session management

async def start_income(user_id):
    income = {
        "step": "amount",
        "amount": None,
        "date": None,
        "time": None,
        "hour": None,
        "description": None,
    }

    await set_session("income", user_id, income)


async def get_income(user_id):
    return await get_session("income", user_id)


async def update_income(user_id, key, value):
    await update_session("income", user_id, key, value)


async def cancel_income(user_id):
    await delete_session("income", user_id)


async def finish_income(user_id):
    return await pop_session("income", user_id)
