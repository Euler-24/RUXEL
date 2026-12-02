class AppError(Exception):
    def __init__(self, code: str, message: str, status: int = 400):
        self.code, self.message, self.status = code, message, status


def corps(code: str, message: str) -> dict:
    return {"erreur": {"code": code, "message": message}}
