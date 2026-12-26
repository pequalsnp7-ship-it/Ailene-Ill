"""Small constant-time credential check for the dashboard's HTTP Basic Auth."""
import base64
import binascii
import hmac

def valid_basic_auth(header, username, password):
    if not username or not password or not header or not header.startswith("Basic "):
        return False
    try:
        decoded = base64.b64decode(header[6:], validate=True).decode("utf-8")
        supplied_user, supplied_password = decoded.split(":", 1)
    except (binascii.Error, UnicodeDecodeError, ValueError):
        return False
    return hmac.compare_digest(supplied_user, username) and hmac.compare_digest(supplied_password, password)
