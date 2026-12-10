
from spendly.infrastructure.session_storage import (
    get_session,
    set_session,
    delete_session,
    pop_session,
)


async def start_expense(user_id: int):
    expense_data = {
        "step": "amount",
        "amount": None,
        "date": None,
        "time": None,
        "hour": None,
        "description": None,
    }

    await set_session("expense", user_id, expense_data)


async def get_expense(user_id: int):
    return await get_session("expense", user_id)


async def update_expense(user_id: int, key: str, value):
    expense = await get_expense(user_id)

    if expense is not None:
        expense[key] = value

        await set_session("expense", user_id, expense)


async def cancel_expense(user_id: int):
    await delete_session("expense", user_id)


async def finish_expense(user_id: int):
    return await pop_session("expense", user_id)
