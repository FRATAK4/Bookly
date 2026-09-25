class DomainError(Exception):
    def __init__(self, description: str) -> None:
        self.description = description
        super().__init__(self.description)


class DomainValidationError(DomainError):
    def __init__(self, errors: list[str]) -> None:
        self.description = f"Validation error: {'; '.join(errors)}"
        super().__init__(self.description)
