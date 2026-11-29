from pathlib import Path

p = Path("sql_to_sqlite.py")
s = p.read_text(encoding="utf-8-sig")

old = '''        source_cur.execute(f"SELECT * FROM [dbo].[{safe_table}]")'''

new = '''        select_columns = []
        for col_name, col_type, nullable, identity in columns:
            if col_type.lower() == "datetimeoffset":
                select_columns.append(
                    f"CONVERT(nvarchar(50), {quote(col_name)}, 127) AS {quote(col_name)}"
                )
            else:
                select_columns.append(quote(col_name))

        source_cur.execute(
            f"SELECT {', '.join(select_columns)} FROM [dbo].[{safe_table}]"
        )'''

if old not in s:
    raise SystemExit("Dəyişdiriləcək kod tapılmadı. Fayl dəyişdirilmədi.")

p.write_text(s.replace(old, new, 1), encoding="utf-8")
print("Kod uğurla yeniləndi!")
