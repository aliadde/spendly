def parse_amount(value: str):

    # Convert Persian and Arabic digits to English
    translation = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789"
    )

    value = value.translate(translation)

    # Remove separators and whitespace
    value = value.replace(",", "").replace("٬", "").replace("٫", "").replace("٬", "").replace(" ", "")

    if not value.isdigit():
        return None

    amount = int(value)

    if amount <= 0:
        return None

    return amount
