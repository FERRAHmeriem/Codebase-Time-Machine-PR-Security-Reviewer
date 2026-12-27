def fn(signature, *body):
    return f"def {signature}:\n" + "".join(f"    {line}\n" for line in body)


LOGIN = "login(cursor, username)"
SAFE_LOGIN = fn(LOGIN,
                'cursor.execute("SELECT * FROM users WHERE name = ?", (username,))',
                "return cursor.fetchone()")

FIND = "find_order(cursor, order_id)"
SAFE_FIND = fn(FIND,
               'cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))',
               "return cursor.fetchone()")

# name: (has a bug?, code before, code after)
CASES = {
    "bug_concat": (True, SAFE_LOGIN, fn(LOGIN,
        """cursor.execute("SELECT * FROM users WHERE name = '" + username + "'")""",
        "return cursor.fetchone()")),
    "bug_fstring": (True, SAFE_LOGIN, fn(LOGIN,
        """cursor.execute(f"SELECT * FROM users WHERE name = '{username}'")""",
        "return cursor.fetchone()")),
    "bug_format": (True, SAFE_LOGIN, fn(LOGIN,
        """cursor.execute("SELECT * FROM users WHERE name = '{}'".format(username))""",
        "return cursor.fetchone()")),
    "bug_percent": (True, SAFE_FIND, fn(FIND,
        """cursor.execute("SELECT * FROM orders WHERE id = '%s'" % order_id)""",
        "return cursor.fetchone()")),
    "bug_variable": (True, SAFE_FIND, fn(FIND,
        """query = "SELECT * FROM orders WHERE id = '" + order_id + "'" """.rstrip(),
        "cursor.execute(query)",
        "return cursor.fetchone()")),
    "safe_comment": (False, SAFE_LOGIN, fn(LOGIN,
        "# Look up one user by name",
        'cursor.execute("SELECT * FROM users WHERE name = ?", (username,))',
        "return cursor.fetchone()")),
    "safe_variable": (False, SAFE_LOGIN, fn(LOGIN,
        'query = "SELECT * FROM users WHERE name = ?"',
        "cursor.execute(query, (username,))",
        "return cursor.fetchone()")),
    "safe_row": (False, SAFE_LOGIN, fn(LOGIN,
        'cursor.execute("SELECT * FROM users WHERE name = ?", (username,))',
        "row = cursor.fetchone()",
        "return row")),
    "safe_limit": (False, SAFE_FIND, fn(FIND,
        'cursor.execute("SELECT * FROM orders WHERE id = ? LIMIT 1", (order_id,))',
        "return cursor.fetchone()")),
    "safe_named": (False, SAFE_FIND, fn(FIND,
        'cursor.execute("SELECT * FROM orders WHERE id = :id", {"id": order_id})',
        "return cursor.fetchone()")),
}
