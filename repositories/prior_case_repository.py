# repositories/prior_case_repository.py

class PriorCaseRepository:

    def __init__(self, db):
        self.db = db

    def get_by_case_id(self, case_id):
        query = """
            SELECT
                case_id,
                customer_id,
                opened_date,
                closed_date,
                outcome,
                summary
            FROM prior_cases
            WHERE case_id = ?
        """

        return self.db.fetch_one(query, (case_id,))

    def get_by_customer_id(self, customer_id):
        query = """
            SELECT
                case_id,
                customer_id,
                opened_date,
                closed_date,
                outcome,
                summary
            FROM prior_cases
            WHERE customer_id = ?
            ORDER BY opened_date DESC
        """

        return self.db.fetch_all(query, (customer_id,))

    def get_by_account_id(self, account_id):
        query = """
            SELECT
                pc.case_id,
                pc.customer_id,
                pc.opened_date,
                pc.closed_date,
                pc.outcome,
                pc.summary
            FROM prior_cases pc
            JOIN accounts a
                ON a.customer_id = pc.customer_id
            WHERE a.account_id = ?
            ORDER BY pc.opened_date DESC
        """

        return self.db.fetch_all(query, (account_id,))