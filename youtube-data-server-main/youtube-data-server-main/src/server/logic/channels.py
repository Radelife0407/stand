from datetime import timedelta, datetime
from ...databases import Channel, StatisticsDB

def find_latest_available(stats_dict, today, max_back_days=2):
    for i in range(max_back_days + 1):
        date_obj = today - timedelta(days=i)
        date_str = date_obj.strftime("%d-%m-%Y")
        if date_str in stats_dict:
            return date_str
    return None


def get_value(stats_dict, date_str, field):
    stat = stats_dict.get(date_str)
    return getattr(stat, field) if stat else None


async def channels_statistics(channel: Channel, statistics_db: StatisticsDB) -> dict:
    data = {}
    data['channel_id'] = channel.channel_id
    data['avatar'] = channel.avatar
    data['title'] = channel.title

    last_statistics = await statistics_db.get_statistics(channel.channel_id)
    stats_dict = {stat.created_at: stat for stat in last_statistics}
    today = datetime.today()
    
    statistics = {}
    subscribers = {"1d": None, "3d": None, "7d": None, "14d": None, "30d": None, "total": None}
    views = {"1d": None, "3d": None, "7d": None, "14d": None, "30d": None, "total": None}
    earnings = {"1d": None, "3d": None, "7d": None, "14d": None, "30d": None}
    video_count = {"1d": None, "3d": None, "7d": None, "14d": None, "30d": None, "total": None}
    
    periodes = [("1d", 1), ("3d", 3), ("7d", 7), ("14d", 14), ("30d", 30)]
    
    for stat in last_statistics:
        if subscribers['total'] is None and stat.subscribers is not None:
            subscribers['total'] = stat.subscribers
        if views['total'] is None and stat.views is not None:
            views['total'] = stat.views
        if video_count['total'] is None and stat.video_count is not None:
            video_count['total'] = stat.video_count

        if video_count['total'] and views['total'] and subscribers['total']:
            break

    for period_name, days in periodes:
        latest_date = find_latest_available(stats_dict, today, max_back_days=2)
        if not latest_date:
            subscribers[period_name] = None
            views[period_name] = None
            video_count[period_name] = None
            continue

        latest_dt = datetime.strptime(latest_date, "%d-%m-%Y")
        past_dt = latest_dt - timedelta(days=days)
        past_date = past_dt.strftime("%d-%m-%Y")

        last_subs = get_value(stats_dict, latest_date, "subscribers")
        past_subs = get_value(stats_dict, past_date, "subscribers")

        
        last_views = get_value(stats_dict, latest_date, "views")
        past_views = get_value(stats_dict, past_date, "views")

        last_videos = get_value(stats_dict, latest_date, "video_count")
        past_videos = get_value(stats_dict, past_date, "video_count")
        
        subscribers[period_name] = (last_subs - past_subs) if last_subs is not None and past_subs is not None else None
        views[period_name] = (last_views - past_views) if last_views is not None and past_views is not None else None
        video_count[period_name] = (last_videos - past_videos) if last_videos is not None and past_videos is not None else None
    
    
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
            earnings[period_name] = f"{earnings_sum:.3f}"
        else:
            earnings[period_name] = None
    
    statistics['subscribers'] = subscribers
    statistics['views'] = views
    statistics['earnings'] = earnings
    statistics['video_count'] = video_count
    data['statistics'] = statistics

    return data

async def channels_statistics_for_days(channel_id: str, days_count: int, type: str, extended: bool, statistics_db: StatisticsDB) -> dict:
    data = {}
    statistics = await statistics_db.statistics_for_days(channel_id, days_count)
    
    stats_dict = {stat.created_at: stat for stat in statistics}

    today = datetime.today()
    
    for i in range(days_count):
        date_obj = today - timedelta(days=i)
        date_str = date_obj.strftime("%d-%m-%Y")
        
        if type == "subs":
            stat = stats_dict.get(date_str)
            data[date_str] = stat.subscribers if stat and stat.subscribers is not None else None
        elif type == "views":
            stat = stats_dict.get(date_str)
            data[date_str] = stat.views if stat and stat.views is not None else None

    
    sorted_keys = list(data.keys())

    for key in sorted_keys[:2]:
        if data[key] is None:
            del data[key]
        else:
            break

    sorted_keys = sorted_keys[::-1]
    
    for _ in range(len(data) - days_count):
        key_to_remove = sorted_keys.pop()
        del data[key_to_remove]  

    arr_values = data.values()
    
    arr_values = [x for x in arr_values if x is not None]
    
    if len(arr_values) > 1:
        data['total'] = arr_values[0] - arr_values[-1]
    else:
        data['total'] = None
        
    if not extended:
        return {"total": data["total"]}
    
    return data
