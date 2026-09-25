from dataclasses import dataclass


@dataclass(frozen=True)
class Notification:
    model: str
    field: str
    message: str

    def __str__(self) -> str:
        return f"{self.model} {self.field}: {self.message}"
