from datetime import datetime, timedelta

from ...databases import Statistic, StatisticsDB

async def earnings_period(channel_id: str, days_count: int, extended: bool, statistics_db: StatisticsDB) -> dict:
    data = {}
    statistics: list[Statistic] = await statistics_db.earnings_period(channel_id, days_count)

    stats_dict = {stat.created_at: stat for stat in statistics}

    today = datetime.today()
    
    for i in range(len(statistics)):
        date_obj = today - timedelta(days=i)
        date_str = date_obj.strftime("%d-%m-%Y")
        
        stat = stats_dict.get(date_str)
        data[date_str] = stat.earnings if stat and stat.earnings is not None else None

    sorted_keys = list(data.keys())
    
    for key in sorted_keys[:4]:
        if data[key] is None:
            del data[key]
        else:
            break

    sorted_keys = sorted_keys[::-1]
    
    for _ in range(len(data) - days_count):
        key_to_remove = sorted_keys.pop()
        del data[key_to_remove]  
    
    summa = 0
    for _, earnings in data.items():
        if earnings:
            summa += float(earnings)
        
    data["total"] = f"{summa:.3f}"
    
    if not extended:
        return {"total": data["total"]}
    
    return data

async def earnings_timeframe(channel_id: str, statistics_db: StatisticsDB) -> dict:
    last_statistics = await statistics_db.get_statistics(channel_id)
    stats_dict = {stat.created_at: stat for stat in last_statistics}
    today = datetime.today()

    data = {"1d": None, "3d": None, "7d": None, "14d": None, "30d": None}
    periodes = [("1d", 1), ("3d", 3), ("7d", 7), ("14d", 14), ("30d", 30)]

    removed = 0
    for i in range(5):  
        date_obj = today - timedelta(days=i)
        date_str = date_obj.strftime("%d-%m-%Y")
        stat = stats_dict.get(date_str)
        
        value = float(stat.earnings) if stat and stat.earnings is not None else None 
        if value is None and removed < 4:
            removed += 1
            periodes = [(period_name, days + 1) for period_name, days in periodes]
            continue
    
    for period_name, days in periodes:
        earnings_sum = 0.0
        counted = 0
        for i in range(days):   
            date_obj = today - timedelta(days=i)
            date_str = date_obj.strftime("%d-%m-%Y")
            stat = stats_dict.get(date_str)
            
            value = float(stat.earnings) if stat and stat.earnings is not None else None
            
            if value is not None:
                earnings_sum += value
                counted += 1
        
        if counted > 0:
            data[period_name] = f"{earnings_sum:.3f}"
        else:
            data[period_name] = None

    return data


async def earnings_between(channel_id: str, start_date: str, finish_date: str, extended: bool, statistics_db: StatisticsDB) -> dict:
    start_dt = datetime.strptime(start_date, "%d-%m-%Y")
    finish_dt = datetime.strptime(finish_date, "%d-%m-%Y")
    today = datetime.today().replace(hour=0, minute=0, second=0, microsecond=0)

    if finish_dt > today:
        finish_dt = today
        
    statistics_between = await statistics_db.statistics_between(
        channel_id, 
        start_dt.strftime("%d-%m-%Y"), 
        finish_dt.strftime("%d-%m-%Y")
    )
    
    stats_map = {stat.created_at: stat.earnings for stat in statistics_between}

    data = {}
    earnings_sum = 0

    current = finish_dt
    while current >= start_dt:
        day_str = current.strftime("%d-%m-%Y")

        if day_str in stats_map and stats_map[day_str] is not None:
            value = float(stats_map[day_str])
            data[day_str] = value
            earnings_sum += value
        else:
            data[day_str] = None

        current -= timedelta(days=1)

    data["total"] = f"{earnings_sum:.3f}"

    if not extended:
        return {"total": data["total"]}

    return data


