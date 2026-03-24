import random
import string

from config import Config


def generate_short_code(length=None):
    """Generate a random short code (a-zA-Z0-9)."""
    length = length or Config.SHORT_CODE_LENGTH
    chars = string.ascii_letters + string.digits
    return "".join(random.choices(chars, k=length))
