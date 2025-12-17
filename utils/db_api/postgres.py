from typing import Union

import asyncpg
from asyncpg import Connection
from asyncpg.pool import Pool

from data import config


class Database:

    def __init__(self):
        self.pool: Union[Pool, None] = None

    async def create(self):
        self.pool = await asyncpg.create_pool(
            user=config.DB_USER,
            password=config.DB_PASS,
            host=config.DB_HOST,
            database=config.DB_NAME
        )

    async def execute(self, command, *args,
                      fetch: bool = False,
                      fetchval: bool = False,
                      fetchrow: bool = False,
                      execute: bool = False
                      ):
        async with self.pool.acquire() as connection:
            connection: Connection
            async with connection.transaction():
                if fetch:
                    result = await connection.fetch(command, *args)
                elif fetchval:
                    result = await connection.fetchval(command, *args)
                elif fetchrow:
                    result = await connection.fetchrow(command, *args)
                elif execute:
                    result = await connection.execute(command, *args)
            return result

    # async def create_table_users(self):
    #     sql = """
    #     CREATE TABLE IF NOT EXISTS Users (
    #     id SERIAL PRIMARY KEY,
    #     full_name VARCHAR(111) NOT NULL,
    #     username varchar(111) NULL,
    #     lang varchar(3) NULL,
    #     carnumber varchar(11) NULL,
    #     texnumber varchar(11) NULL,
    #     texsery varchar(11) NULL,
    #     telegram_id BIGINT NOT NULL UNIQUE
    #     );
    #     """
    #     await self.execute(sql, execute=True)
    #
    # async def create_table_cars_info(self):
    #     sql = """
    #     CREATE TABLE IF NOT EXISTS Cars (
    #     id SERIAL PRIMARY KEY,
    #     carnumber varchar(11) NULL UNIQUE,
    #     texnumber varchar(11) NULL,
    #     texsery varchar(11) NULL,
    #     telegram_id BIGINT NOT NULL
    #     );
    #     """
    #     await self.execute(sql, execute=True)
    #
    @staticmethod
    def format_args(sql, parameters: dict):
        sql += " AND ".join([
            f"{item} = ${num}" for num, item in enumerate(parameters.keys(),
                                                          start=1)
        ])
        return sql, tuple(parameters.values())

    async def add_user(self, tg_id, first_name):
        sql = "INSERT INTO all_telegramusermodel (tg_id, first_name) VALUES($1, $2) returning *"
        return await self.execute(sql, tg_id, first_name, fetchrow=True)

    async def select_all_users(self):
        sql = "SELECT * FROM Users"
        return await self.execute(sql, fetch=True)

    async def select_user(self, telegram_id):
        sql = "SELECT * FROM Users WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, fetchrow=True)

    async def count_users(self):
        sql = "SELECT COUNT(*) FROM Users"
        return await self.execute(sql, fetchval=True)

    async def update_user_username(self, username, telegram_id):
        sql = "UPDATE Users SET username=$1 WHERE telegram_id=$2"
        return await self.execute(sql, username, telegram_id, execute=True)

    async def update_user_lang(self, lang, telegram_id):
        sql = "UPDATE Users SET lang=$1 WHERE telegram_id=$2"
        return await self.execute(sql, lang, telegram_id, execute=True)

    async def select_car(self, telegram_id):
        sql = "SELECT * FROM Cars WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, fetchrow=True)

    async def select_carr(self, carnumber):
        sql = "SELECT * FROM Cars WHERE carnumber=$1"
        return await self.execute(sql, carnumber, fetchrow=True)

    async def add_car(self, carnumber, texnumber, texsery, telegram_id):
        sql = "INSERT INTO cars (carnumber,texnumber,texsery,telegram_id) VALUES($1,$2,$3,$4) returning *"
        return await self.execute(sql, carnumber, texnumber, texsery, telegram_id, fetchrow=True)

    async def update_user_carnumber(self, carnumber, telegram_id):
        sql = "UPDATE Cars SET carnumber=$1 WHERE telegram_id=$2"
        return await self.execute(sql, carnumber, telegram_id, execute=True)

    async def update_user_texnumber(self, texnumber, telegram_id):
        sql = "UPDATE Cars SET texnumber=$1 WHERE telegram_id=$2"
        return await self.execute(sql, texnumber, telegram_id, execute=True)

    async def update_user_texsery(self, texsery, telegram_id):
        sql = "UPDATE Cars SET texsery=$1 WHERE telegram_id=$2"
        return await self.execute(sql, texsery, telegram_id, execute=True)

    async def delete_car(self, carnumber, texnumber, texsery, telegram_id):
        sql = "DELETE FROM Cars WHERE carnumber=$1 and texnumber=$2 and texsery=$3 and telegram_id=$4"
        await self.execute(sql, carnumber, texnumber, texsery, telegram_id, execute=True)

    async def delete_users(self):
        await self.execute("DELETE FROM Users WHERE TRUE", execute=True)

    async def drop_users(self):
        await self.execute("DROP TABLE Users", execute=True)

    async def drop_cars(self):
        await self.execute("DROP TABLE Cars", execute=True)
