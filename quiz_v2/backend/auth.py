"""BACKEND - Login / Register (PBKDF2 password hashing - the plain password is never stored)."""
import hashlib
import hmac
import os
import re

from backend import database as db


def _hash(password, salt_hex):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 120_000).hex()


def register(username, password, avatar="🙂"):
    username = username.strip()
    if not re.fullmatch(r"[A-Za-z]{3,20}", username):
        return False, "Username must contain only alphabets (A-Z), 3 to 20 letters. No numbers, spaces or symbols."
    if len(password) < 4:
        return False, "Password must be at least 4 characters long."
    salt = os.urandom(16).hex()
    if db.create_user(username, _hash(password, salt), salt, avatar):
        return True, "Account created! You can now log in."
    return False, "This username is already taken."


def login(username, password):
    row = db.get_user(username.strip())
    if not row:
        return False, "User not found.", "🙂"
    _, pw_hash, salt, avatar = row
    if hmac.compare_digest(pw_hash, _hash(password, salt)):
        return True, "Welcome back!", avatar
    return False, "Incorrect password.", "🙂"
