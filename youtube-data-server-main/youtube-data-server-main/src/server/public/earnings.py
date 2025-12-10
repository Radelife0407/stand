from fastapi import Query
from datetime import datetime
import calendar

from ..app_init import app
from ..utils import build_response, get_channel_with_verif, normalize_date
from ..logic import earnings_period, earnings_timeframe, earnings_between
from ...databases import StatisticsDB

@app.post("/earnings/set")
async def earnings_set(channel_id: str = Query(...), created_at: str = Query(...), earnings: str  | float = Query(...), api_key: str = Query(...)):
    channel = await get_channel_with_verif(channel_id, api_key)

    created_at = normalize_date(created_at)
    if type(earnings) == str:
        earnings = f"{float(earnings.replace(',','.')):.3f}"
    else:
        earnings = f"{earnings:.3f}"
    
    if channel:
        statistics_db: StatisticsDB = app.state.statistics_db
        await statistics_db.update_earnings(channel_id, created_at, earnings)
        return build_response(success=True)
    else:
        return build_response(success=False, error="not found")

@app.delete("/earnings/delete")
async def earnings_delete(channel_id: str = Query(...), created_at: str = Query(...), api_key: str = Query(...)):
    channel = await get_channel_with_verif(channel_id, api_key)
    
    created_at = normalize_date(created_at)
    
    earnings = None

    if channel:
        statistics_db: StatisticsDB = app.state.statistics_db
        await statistics_db.update_earnings(channel_id, created_at, earnings)
        return build_response(success=True)
    else:
        return build_response(success=False, error="not found") 
    
@app.get("/earnings/period/get")
async def earnings_period_get(channel_id: str = Query(...), days_count: int = Query(...), extended: bool = Query(default=False), api_key: str = Query(...)):
    channel = await get_channel_with_verif(channel_id, api_key)

    if channel:
        statistics_db: StatisticsDB = app.state.statistics_db
        
        data = await earnings_period(channel_id, days_count, extended, statistics_db)
        return build_response(success=True, data=data)
    else:
        return build_response(success=False, error="not found")

@app.get("/earnings/period/mass/get")
async def earnings_period_mass_get(channel_ids: str = Query(...), days_count: int = Query(...), extended: bool = Query(default=False), api_key: str = Query(...)):
    data = {}
    channel_ids = [channel_id.strip() for channel_id in channel_ids.split(',')]
    for channel_id in channel_ids:
        channel = await get_channel_with_verif(channel_id, api_key)

        if channel:
            statistics_db: StatisticsDB = app.state.statistics_db
            
            channel_data = await earnings_period(channel_id, days_count, extended, statistics_db)
            data[channel_id] = channel_data

    return build_response(success=True, data=data)

@app.get("/earnings/timeframe/get")
async def earnings_timeframe_get(channel_id: str = Query(...), api_key: str = Query(...)):
    channel = await get_channel_with_verif(channel_id, api_key)

    if channel:
        statistics_db: StatisticsDB = app.state.statistics_db
        
        data = await earnings_timeframe(channel_id, statistics_db)
        return build_response(success=True, data=data)
    else:
        return build_response(success=False, error="not found")

@app.get("/earnings/timeframe/mass/get")
async def earnings_timeframe_mass_get(channel_ids: str = Query(...), api_key: str = Query(...)):
    data = {}
    channel_ids = [channel_id.strip() for channel_id in channel_ids.split(',')]
    for channel_id in channel_ids:
        channel = await get_channel_with_verif(channel_id, api_key)

        if channel:
            statistics_db: StatisticsDB = app.state.statistics_db
            
            channel_data = await earnings_timeframe(channel_id, statistics_db)
            data[channel_id] = channel_data

    return build_response(success=True, data=data)

@app.get("/earnings/between/get")
async def earnings_between_get(channel_id: str = Query(...), start_date: str = Query(...), finish_date: str = Query(...), extended: bool = Query(default=False), api_key: str = Query(...)):
    channel = await get_channel_with_verif(channel_id, api_key)

    if channel:
        statistics_db: StatisticsDB = app.state.statistics_db
        
        data = await earnings_between(channel_id, start_date, finish_date, extended, statistics_db)
        return build_response(success=True, data=data)
    else:
        return build_response(success=False, error="not found")

@app.get("/earnings/between/mass/get")
async def earnings_between_mass_get(channel_ids: str = Query(...), start_date: str = Query(...), finish_date: str = Query(...), extended: bool = Query(default=False), api_key: str = Query(...)):
    data = {}
    channel_ids = [channel_id.strip() for channel_id in channel_ids.split(',')]
    for channel_id in channel_ids:
        channel = await get_channel_with_verif(channel_id, api_key)

        if channel:
            statistics_db: StatisticsDB = app.state.statistics_db
            
            channel_data = await earnings_between(channel_id, start_date, finish_date, extended, statistics_db)
            data[channel_id] = channel_data

    return build_response(success=True, data=data)

@app.get("/earnings/monthly/get")
async def earnings_monthly_get(channel_id: str = Query(...), year: int = Query(...), month: int = Query(...), extended: bool = Query(default=False), api_key: str = Query(...)):
    channel = await get_channel_with_verif(channel_id, api_key)

    if channel:
        statistics_db: StatisticsDB = app.state.statistics_db
        
        start_date = datetime(year, month, 1).strftime("%d-%m-%Y")
        _, last_day = calendar.monthrange(year, month)
        finish_date = datetime(year, month, last_day).strftime("%d-%m-%Y")
        
        data = await earnings_between(channel_id, start_date, finish_date, extended, statistics_db)
        return build_response(success=True, data=data)
    else:
        return build_response(success=False, error="not found")

@app.get("/earnings/monthly/mass/get")
async def earnings_monthly_get(channel_ids: str = Query(...), year: int = Query(...), month: int = Query(...), extended: bool = Query(default=False), api_key: str = Query(...)):
    data = {}
    channel_ids = [channel_id.strip() for channel_id in channel_ids.split(',')]
    for channel_id in channel_ids:
        channel = await get_channel_with_verif(channel_id, api_key)

        if channel:
            statistics_db: StatisticsDB = app.state.statistics_db
            
            start_date = datetime(year, month, 1).strftime("%d-%m-%Y")
            _, last_day = calendar.monthrange(year, month)
            finish_date = datetime(year, month, last_day).strftime("%d-%m-%Y")
            
            channel_data = await earnings_between(channel_id, start_date, finish_date, extended, statistics_db)
            data[channel_id] = channel_data

    return build_response(success=True, data=data)