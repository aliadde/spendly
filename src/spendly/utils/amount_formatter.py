def format_amount(amount: str) -> str:
    result = ""

    for i, digit in enumerate(reversed(str(amount))):
        if i > 0 and i % 3 == 0:
            result = "٫" + result

        result = digit + result

    return result


