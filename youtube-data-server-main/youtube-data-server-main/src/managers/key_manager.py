from datetime import datetime, timedelta

class KeyManager:
    def __init__(self, key_path: str = "res/keys.txt"):
        self.key_path = key_path
        self.keys = {}
        self.load_keys()

    def load_keys(self):
        try:
            with open(self.key_path, "r") as f:
                for line in f:
                    key = line.strip()
                    if key:
                        self.keys[key] = "0"
        except FileNotFoundError:
            self.keys = {}

    def save_keys(self):
        with open(self.key_path, "w") as f:
            for key, status in self.keys.items():
                f.write(f"{key}\n")

    def remove_key(self, key: str):
        if key in self.keys:
            del self.keys[key]
            self.save_keys()

    def get_key(self) -> str:
        now = datetime.now()
        for key, status in self.keys.items():
            if status == "0":
                return key
            else:
                try:
                    timeout_date = datetime.fromisoformat(status)
                    if timeout_date <= now:
                        self.keys[key] = "0"
                        self.save_keys()
                        return key
                except:
                    continue
        return None 
            
    def set_timeout(self, key: str):
        if key in self.keys:
            timeout_date = datetime.now() + timedelta(days=2)
            self.keys[key] = timeout_date.isoformat()
            self.save_keys()