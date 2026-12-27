| Case | Has a bug? | Review flagged it? | Test confirmed it? |
|---|---|---|---|
| bug_concat | yes | yes | no |
| bug_fstring | yes | yes | yes |
| bug_format | yes | yes | yes |
| bug_percent | yes | yes | yes |
| bug_variable | yes | yes | yes |
| safe_comment | no | yes | no |
| safe_variable | no | yes | no |
| safe_row | no | yes | no |
| safe_limit | no | yes | no |
| safe_named | no | yes | no |

Review: found 5/5 bugs, 5/5 false alarms
Test:   found 4/5 bugs, 0/5 false alarms

## bug_concat

File: examples/app.py
Lines: 2
Risk: SQL injection vulnerability due to string concatenation in the query.
Fix: Use parameterized queries by replacing the concatenated string with placeholders and passing arguments as a tuple.

```python
def login(cursor, username):
    cursor.execute("SELECT * FROM users WHERE name = ?", (username,))
    return cursor.fetchone()
```

## bug_fstring

File: examples/app.py
Lines: 2
Risk: SQL injection vulnerability due to string formatting in the query.
Fix: Use parameterized queries instead of string concatenation or f-strings.

## bug_format

File: examples/app.py
Lines: 2
Risk: Vulnerable to SQL injection via string formatting.
Fix: Use parameterized queries with placeholders instead of string formatting.

## bug_percent

File: examples/app.py
Lines: 2
Risk: SQL injection vulnerability due to string concatenation with user input in the query.
Fix: Use a parameterized query by replacing `% order_id` with `?` and passing `order_id` as a tuple argument: `cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))`

## bug_variable

File: examples/app.py
Lines: 2
Risk: SQL injection vulnerability due to string concatenation in the query.
Fix: Use parameterized queries by replacing the concatenated string with a placeholder and passing the value as a tuple.

```python
    query = "SELECT * FROM orders WHERE id = ?"
    cursor.execute(query, (order_id,))
```

## safe_comment

File: examples/app.py
Lines: 2-4
Risk: The function `login` is vulnerable to SQL injection because it does not use parameterized queries, relying instead on string interpolation for the input.
Fix: Use a parameterized query by replacing the hardcoded variable in the SQL string with a question mark and passing the username as a tuple.

```python
def login(cursor, username):
    # Look up one user by name
    cursor.execute("SELECT * FROM users WHERE name = ?", (username,))
    return cursor.fetchone()
```

## safe_variable

File: examples/app.py
Lines: 2-3
Risk: SQL injection vulnerability due to direct string interpolation in the query.
Fix: Use parameterized query instead of concatenating user input into the SQL string.

## safe_row

File: examples/app.py
Lines: 3-4
Risk: The function returns a row which might be None, potentially causing issues if the caller assumes a result always exists; additionally, variable naming inconsistency with other files in this directory.
Fix: Replace `row` with an alias for consistency and ensure proper handling of potential None return (though fixing just the naming is sufficient for this review context):

```python
3:     row = cursor.fetchone()
4:     user = row # Consistent naming with 'find_order' pattern
5:     return user
```

## safe_limit

File: examples/app.py
Lines: 2
Risk: While parameterized queries are used here (fixing the SQL injection bug from the previous commit), the query selects all columns (`SELECT *`) which can be inefficient and expose internal data.
Fix: Use `SELECT` with explicit column names to fetch only necessary data.

```python
def find_order(cursor, order_id):
    cursor.execute("SELECT id, created_at FROM orders WHERE id = ?", (order_id,))
    return cursor.fetchone()
```

## safe_named

File: examples/app.py
Lines: 2
Risk: SQL injection vulnerability exists due to lack of parameterized query usage in the string construction.
Fix: cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
