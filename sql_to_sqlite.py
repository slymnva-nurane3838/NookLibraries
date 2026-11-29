import pyodbc
import sqlite3
import datetime
import decimal
import uuid
import os
from pathlib import Path

server = r"SÜLEYMANOVA-NUR\SQLEXPRESS"
connection = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={server};"
    "DATABASE=NookLibraries;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes"
)

output = Path("NookLibraries_copy.sqlite3")
temporary = Path("NookLibraries_copy_building.sqlite3")

if output.exists() or temporary.exists():
    raise SystemExit("Bu adda fayl artıq mövcuddur. Heç bir fayl dəyişdirilmədi.")

def quote(name):
    return '"' + name.replace('"', '""') + '"'

def sqlite_type(sql_type):
    t = sql_type.lower()
    if t in ("int", "bigint", "smallint", "tinyint", "bit"):
        return "INTEGER"
    if t in ("decimal", "numeric", "money", "smallmoney"):
        return "NUMERIC"
    if t in ("float", "real"):
        return "REAL"
    if t in ("binary", "varbinary", "image", "timestamp", "rowversion"):
        return "BLOB"
    return "TEXT"

def convert(value):
    if value is None:
        return None
    if isinstance(value, (datetime.datetime, datetime.date, datetime.time)):
        return value.isoformat()
    if isinstance(value, decimal.Decimal):
        return str(value)
    if isinstance(value, uuid.UUID):
        return str(value)
    if isinstance(value, (bytearray, memoryview)):
        return bytes(value)
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (str, int, float, bytes)):
        return value
    return str(value)

sql_conn = pyodbc.connect(connection)
sql_cur = sql_conn.cursor()

tables = sql_cur.execute("""
    SELECT t.name
    FROM sys.tables t
    JOIN sys.schemas s ON t.schema_id = s.schema_id
    WHERE s.name = 'dbo'
    ORDER BY t.name
""").fetchall()

db = sqlite3.connect(temporary)
db_cur = db.cursor()

try:
    for item in tables:
        table = item[0]
        obj_name = "dbo." + table

        columns = sql_cur.execute("""
            SELECT c.name, ty.name, c.is_nullable, c.is_identity
            FROM sys.columns c
            JOIN sys.types ty ON c.user_type_id = ty.user_type_id
            WHERE c.object_id = OBJECT_ID(?)
            ORDER BY c.column_id
        """, obj_name).fetchall()

        primary_keys = sql_cur.execute("""
            SELECT c.name
            FROM sys.indexes i
            JOIN sys.index_columns ic
              ON i.object_id = ic.object_id
             AND i.index_id = ic.index_id
            JOIN sys.columns c
              ON ic.object_id = c.object_id
             AND ic.column_id = c.column_id
            WHERE i.object_id = OBJECT_ID(?)
              AND i.is_primary_key = 1
            ORDER BY ic.key_ordinal
        """, obj_name).fetchall()

        pk_names = [x[0] for x in primary_keys]
        definitions = []

        for col_name, col_type, nullable, identity in columns:
            definition = f"{quote(col_name)} {sqlite_type(col_type)}"

            if len(pk_names) == 1 and col_name == pk_names[0]:
                if identity and sqlite_type(col_type) == "INTEGER":
                    definition += " PRIMARY KEY AUTOINCREMENT"
                else:
                    definition += " PRIMARY KEY"
            elif not nullable:
                definition += " NOT NULL"

            definitions.append(definition)

        if len(pk_names) > 1:
            definitions.append(
                "PRIMARY KEY (" + ", ".join(quote(x) for x in pk_names) + ")"
            )

        db_cur.execute(
            f"CREATE TABLE {quote(table)} ({', '.join(definitions)})"
        )

        names = [x[0] for x in columns]
        insert_sql = (
            f"INSERT INTO {quote(table)} "
            f"({', '.join(quote(x) for x in names)}) "
            f"VALUES ({', '.join('?' for x in names)})"
        )

        source_cur = sql_conn.cursor()
        safe_table = table.replace("]", "]]")
        select_columns = []
        for col_name, col_type, nullable, identity in columns:
            if col_type.lower() == "datetimeoffset":
                select_columns.append(
                    f"CONVERT(nvarchar(50), {quote(col_name)}, 127) AS {quote(col_name)}"
                )
            else:
                select_columns.append(quote(col_name))

        source_cur.execute(
            f"SELECT {', '.join(select_columns)} FROM [dbo].[{safe_table}]"
        )

        total = 0
        while True:
            rows = source_cur.fetchmany(500)
            if not rows:
                break

            values = [
                tuple(convert(value) for value in row)
                for row in rows
            ]
            db_cur.executemany(insert_sql, values)
            total += len(values)

        db.commit()
        print(f"{table}: {total} qeyd köçürüldü")

    db.close()
    sql_conn.close()
    os.replace(temporary, output)

    print("\nKÖÇÜRMƏ TAMAMLANDI!")
    print(f"Yaradılan fayl: {output.resolve()}")

except Exception:
    db.close()
    sql_conn.close()
    raise
