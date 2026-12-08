# this script is to initialize the database: create a new one, with the RLS and the policies
# this script can delete all the data in the database so be careful
from src.database.database import create_db_and_tables

create_db_and_tables(re_create=False) # Set to True to recreate all the database
