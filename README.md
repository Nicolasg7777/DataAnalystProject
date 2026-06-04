# Data Merge Scenarios (SQL)

a small SQL project that shows the different ways you can merge two tables - a `source` and a `target` - and what happens to the data in each case. it loads the data from two csv files into sqlite, runs 7 different merge/update scenarios, and prints the results so you can compare them.

i built this to practice SQL merge logic: updates, upserts, null handling, and appends. these are the same operations you run in real ETL when you load new data into a table that already exists.

## what it does

it starts with two tables loaded from csv:

- `source.csv` - the new/incoming data
- `target.csv` - the existing data

they both have an `id` and a `val`. the `id` is what links them. then it builds 7 result tables, one per scenario:

1. **update** - overwrite target with source for every matching id (nulls included)
2. **update null-fill** - only fill in target rows where the value is null
3. **update override** - source wins, but only where source is not null
4. **merge** - update matching rows AND add the source rows target doesn't have
5. **merge null-fill** - same as merge, but only fills target's nulls
6. **merge override** - merge, but source only wins where it is not null
7. **append** - stack both tables together and keep everything, duplicates included

## the data

the tables are tiny on purpose so you can see exactly what each scenario does to every row. an empty value in the csv gets loaded as a real NULL (not an empty string), which is what the null-handling scenarios depend on.

## how to run it

1. clone the repo
2. keep `source.csv` and `target.csv` in the same folder as `main.py`
3. run it:
   ```
   python main.py
   ```

it creates `database.db`, loads the two csvs, runs all 7 scenarios, and prints each result table. only uses the python standard library (`sqlite3` and `csv`), so there is nothing to install.

## what i learned

- the difference between an UPDATE (only changes rows that already exist) and a MERGE/upsert (updates the matches AND inserts new rows)
- how much NULLs change things - "fill the nulls" and "override" give completely different results off the same two tables
- `UNION ALL` keeps duplicates, which is exactly what makes append different from a merge
- a CSV has no NULL, so you have to turn empty cells into real NULLs yourself when you load them
