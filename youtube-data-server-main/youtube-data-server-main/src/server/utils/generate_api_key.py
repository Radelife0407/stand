import hashlib
from datetime import datetime

def generate_api_key(username: str) -> str:
    api_key_text = f"{username}huipizda{datetime.now()}vodichka"
    return hashlib.sha256(api_key_text.encode('utf-8')).hexdigest()