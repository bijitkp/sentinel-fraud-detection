# repositories/account_repository.py

class AccountRepository:

    def __init__(self, db):
        self.db = db

    def get_by_id(self, account_id):
        query = """
            SELECT
                account_id,
                customer_id,
                opened_date,
                product,
                status,
                credit_limit
            FROM accounts
            WHERE account_id = ?
        """

        return self.db.fetch_one(query, (account_id,))

    def get_by_customer_id(self, customer_id):
        query = """
            SELECT
                account_id,
                customer_id,
                opened_date,
                product,
                status,
                credit_limit
            FROM accounts
            WHERE customer_id = ?
            ORDER BY account_id
        """

        return self.db.fetch_all(query, (customer_id,))

    def get_customer_id(self, account_id):
        query = """
            SELECT customer_id
            FROM accounts
            WHERE account_id = ?
        """

        row = self.db.fetch_one(query, (account_id,))

        if row is None:
            return None

        return row["customer_id"]