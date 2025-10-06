from databases import Database 

DATABASE_URL = "mysql+aiomysql://root:1234@localhost:3306/ventasdb"

database = Database(DATABASE_URL)

async def get_db()-> Database:
    return database