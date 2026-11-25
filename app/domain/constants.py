from datetime import timedelta

CURRENCIES = ["USD", "EUR", "GBP", "PLN"]
BUSINESS_TYPES = ["barber_shop", "tatoo_saloon"]
MIN_PRICE = 0
MAX_PRICE = 1000000
COORDINATES_ACCURACY = 5

NAME_REGEX = {
    "regex": r"^[a-zA-Z0-9][a-zA-Z0-9\s\-\'&.,]{0,98}[a-zA-Z0-9]$",
    "description": "Name has to be 2 to 100 characters long, start and end with a letter or number, and contain only letters, numbers, spaces, hyphens, ampersands, apostrophes, commas, or dots",
}
DESCRIPTION_REGEX = {
    "regex": r"(?s)^\S.{0,1998}\S$",
    "description": "Description has to be 2 to 2000 characters long and cannot start or end with whitespace",
}
EMAIL_REGEX = {
    "regex": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,7}",
    "description": "Email has to be a valid address containing an '@' symbol and a domain",
}
PHONE_REGEX = {
    "regex": r"^\+?[1-9][0-9]{7,14}$",
    "description": "Phone number has to be 8 to 15 digits long and may start with a '+' sign",
}
USER_NAME_REGEX = {
    "regex": r"^[a-zA-Z0-9\s\-']{2,30}$",
    "description": "Name has to be 2 to 30 characters long and contain only English letters, digits, spaces, hyphens, or apostrophes",
}
PASSWORD_REGEX = {
    "regex": r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$",
    "description": "Password has to be at least 8 characters long and include an uppercase letter, a lowercase letter, a number, and a special character",
}

MAX_SLOTS_AVAILABLE = 1000
MIN_IN_ADVANCE_TIME, MAX_IN_ADVANCE_TIME = timedelta(weeks=1), timedelta(weeks=12)
MAX_SERVICE_COUNT = 30


def NOTIFICATION_FORMAT(model: str, field: str, message: str) -> str:
    return f"{model} {field}: {message}"


def VALIDATION_ERROR_DESCRIPTION_FORMAT(errors: list[str]) -> str:
    return "Validation error: " + "; ".join(errors)
