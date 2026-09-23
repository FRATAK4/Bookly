class DomainError(Exception):
    def __init__(self, description: str) -> None:
        self.description = description
        super().__init__(self.description)


class DomainValidationError(DomainError):
    def __init__(self, model: str, attribute: str, message: str) -> None:
        self.description = f"{model} {attribute} is incorrect - {message}"
        super().__init__(self.description)
