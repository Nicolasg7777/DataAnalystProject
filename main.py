#import sqlite3 and i will be using python with it.
import sqlite3
# csv lets us read the source.csv and target.csv files.
import csv

# Creating database.
conn = sqlite3.connect('database.db')
cursor = conn.cursor()

#Creating a drop table to be able to run these over and over.
cursor.execute('''DROP TABLE IF EXISTS source''')
cursor.execute('''DROP TABLE IF EXISTS target''')
cursor.execute('''DROP TABLE IF EXISTS result_update''')
cursor.execute('''DROP TABLE IF EXISTS result_update_fill''')
cursor.execute('''DROP TABLE IF EXISTS result_update_override''')
cursor.execute('''DROP TABLE IF EXISTS result_merge''')
cursor.execute('''DROP TABLE IF EXISTS result_merge_null_fill''')
cursor.execute('''DROP TABLE IF EXISTS result_merge_override''')
cursor.execute('''DROP TABLE IF EXISTS result_append''')

# Created the table 'source' in order to hold the information later.
cursor.execute('''
    CREATE TABLE source(
    id INTEGER PRIMARY KEY,
    val TEXT
    )
''')
# Created the table 'target' in order to hold the information later.
cursor.execute('''
    CREATE TABLE target(
    id INTEGER PRIMARY KEY,
    val TEXT
    )
''')

# Reading the data from source.csv and loading it into the source table.
# an empty val in the csv becomes a real NULL (not an empty string), which the
# merge scenarios below depend on.
with open("source.csv", newline="") as f:
    for row in csv.DictReader(f):
        val = row["val"] if row["val"] else None
        cursor.execute("INSERT INTO source (id, val) VALUES (?, ?)", (int(row["id"]), val))

# Reading the data from target.csv and loading it into the target table.
with open("target.csv", newline="") as f:
    for row in csv.DictReader(f):
        val = row["val"] if row["val"] else None
        cursor.execute("INSERT INTO target (id, val) VALUES (?, ?)", (int(row["id"]), val))

# CREATING tables here and assigning where we get our information from.
cursor.execute("CREATE TABLE result_update AS SELECT * FROM target")
cursor.execute("CREATE TABLE result_update_null_fill AS SELECT * FROM target")
cursor.execute("CREATE TABLE result_update_override AS SELECT * FROM target")
cursor.execute("CREATE TABLE result_merge AS SELECT * FROM target")
cursor.execute("CREATE TABLE result_merge_null_fill AS SELECT * FROM target")
cursor.execute("CREATE TABLE result_merge_override AS SELECT * FROM target")

# Scenario 1 update. Overwrites target values with source values for all matching IDs, Nulls included.
cursor.execute('''
    UPDATE result_update
    SET val = (SELECT val FROM source WHERE source.id = result_update.id)
    WHERE id IN (SELECT id FROM source)''')

# Scenario 2. targets values that are null are replaced by source values.
cursor.execute('''
    UPDATE result_update_null_fill
    SET val = (SELECT val FROM source WHERE source.id = result_update_null_fill.id)
    WHERE id IN (SELECT id FROM target WHERE target.val is NULL)''')

# Scenario 3. source overrides values for target. Where source is null, target values are used.
cursor.execute('''
    UPDATE result_update_override
    SET val = (SELECT val FROM source WHERE source.id = result_update_override.id)
    WHERE id IN (SELECT id FROM source WHERE source.val IS NOT NULL)''')


# Scenario 4. Source merges to target and wins. since source does not have row 5 it keeps the value from target.
cursor.execute('''
    UPDATE result_merge
    SET val = (SELECT val FROM source WHERE source.id = result_merge.id)
    WHERE id IN (SELECT id FROM source)''')

cursor.execute('''
    INSERT INTO result_merge(id, val)
    SELECT id, val FROM source
    WHERE id NOT IN (SELECT id FROM result_merge)''')

# Scenario 5. Fills null values in target. preserves the non-null values in target.
cursor.execute('''
    UPDATE result_merge_null_fill
    SET val = (SELECT val FROM source WHERE source.id = result_merge_null_fill.id)
    WHERE id IN(SELECT id FROM source)
    AND val is NULL''')

cursor.execute('''
    INSERT INTO result_merge_null_fill(id, val)
    SELECT id, val FROM source
    WHERE id NOT IN (SELECT id FROM result_merge_null_fill)''')

# Scenario 6. where ever source is not null it overrides target values.
cursor.execute('''
    UPDATE result_merge_override
    SET val = (SELECT val FROM source WHERE source.id = result_merge_override.id)
    WHERE id IN (SELECT id FROM source  WHERE source.val IS NOT NULL)''')

cursor.execute('''
    INSERT INTO result_merge_override(id, val)
    SELECT id, val FROM source
    WHERE id NOT IN (SELECT id FROM result_merge_override)''')

# Scenario 7. Combines all rows from both tables with no deduplication and duplicate IDs are kept.
cursor.execute('''
    CREATE TABLE result_append AS
    SELECT id, val FROM target
    UNION ALL
    SELECT id, val FROM source''')


# Queries. Printing the tables.
cursor.execute("SELECT * FROM source")
print("source:", cursor.fetchall())

cursor.execute("SELECT * FROM target")
print("target:", cursor.fetchall())

cursor.execute("SELECT * FROM result_update")
print("result:", cursor.fetchall())

cursor.execute("SELECT * FROM result_update_null_fill")
print("result_null_fill:", cursor.fetchall())

cursor.execute("SELECT * FROM result_update_override")
print("result_update_override:", cursor.fetchall())

cursor.execute("SELECT * FROM result_merge ORDER BY id")
print("result_merge:", cursor.fetchall())

cursor.execute("SELECT * FROM result_merge_null_fill ORDER BY id")
print("result_merge_null_fill:", cursor.fetchall())

cursor.execute("SELECT * FROM result_merge_override ORDER BY id")
print("result_merge_override:", cursor.fetchall())

cursor.execute("SELECT * FROM result_append ORDER BY id")
print("result_append:", cursor.fetchall())

conn.commit()
