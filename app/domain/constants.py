CURRENCIES = ["USD", "EUR", "GBP", "PLN"]
BUSINESS_TYPES = ["barber_shop", "tatoo_saloon"]
MIN_PRICE = 0
MAX_PRICE = 1000000
MAX_NAME_LENGTH = 100
COORDINATES_ACCURACY = 5

EMAIL_REGEX = {
    "regex": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,7}",
    "description": "Email has to be a valid address containing an '@' symbol and a domain",
}
PHONE_REGEX = {
    "regex": r"^\\+?[1-9][0-9]{7,14}$",
    "description": "Phone number has to be 8 to 15 digits long and may start with a '+' sign",
}
USER_NAME_REGEX = {
    "regex": r"^[\p{L}\p{M}\s\-']{2,30}$",
    "description": "Name has to be 2 to 30 characters long and contain only letters, spaces, hyphens, or apostrophes",
}
PASSWORD_REGEX = {
    "regex": r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$",
    "description": "Password has to be at least 8 characters long and include an uppercase letter, a lowercase letter, a number, and a special character",
}

MAX_SLOTS_AVAILABLE = 1000
