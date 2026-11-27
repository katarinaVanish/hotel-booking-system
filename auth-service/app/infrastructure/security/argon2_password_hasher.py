from pwdlib import PasswordHash as PwdlibPasswordHash

from app.application.ports.password_hasher import PasswordHasher


class Argon2PasswordHasher(PasswordHasher):

    def __init__(self):
        self.hasher = PwdlibPasswordHash.recommended()

    def hash(self, password: str) -> str:
        return self.hasher.hash(password)

    def verify(self, password: str, password_hash: str) -> bool:
        return self.hasher.verify(password, password_hash)