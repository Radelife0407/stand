from datetime import datetime

def normalize_date(date_str: str) -> str:
    try:
        dt = datetime.strptime(date_str, "%d-%m-%Y")
        return dt.strftime("%d-%m-%Y")
    except ValueError:
        pass

    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%d-%m-%Y")
    except ValueError:
        pass
