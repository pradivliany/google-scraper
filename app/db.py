from pathlib import Path

import aiosqlite


class Database:
    def __init__(self, db_path: Path = None):
        self.db_path = db_path if db_path else Path(__file__).parent.parent / "google_scrapper.db"

    async def setup_db(self):
        async with aiosqlite.connect(self.db_path) as db:
            stmt = "create table if not exists searches (id integer primary key autoincrement);"
            await db.execute(stmt)
            await db.commit()

    async def add_one_search(self):
        async with aiosqlite.connect(self.db_path) as db:
            stmt = "insert into searches default values;"
            cursor = await db.execute(stmt)
            await db.commit()
            return cursor.lastrowid

    async def get_total_count(self) -> int:
        async with aiosqlite.connect(self.db_path) as db:
            stmt = "select count(*) from searches;"
            cursor = await db.execute(stmt)
            row = await cursor.fetchone()
            return row[0] if row else 0
