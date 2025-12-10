import asyncio

from src.databases import UsersDB, ChannelsDB, StatisticsDB, init_db
from src.server import app, run_server
from src.statistics_while import statistics_while
from src.db_backups_while import db_backups_while

async def main():
    engine = await init_db()
    app.state.users_db = UsersDB(engine)
    app.state.channels_db = ChannelsDB(engine)
    app.state.statistics_db = StatisticsDB(engine)
    
    await asyncio.gather(
        run_server()
    )
    
if __name__ == "__main__":
    asyncio.run(main())
    