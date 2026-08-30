# repositories/dispute_repository.py

class DisputeRepository:

    def __init__(self, db):
        self.db = db

    def get_by_dispute_id(self, dispute_id):
        query = """
            SELECT
                dispute_id,
                txn_id,
                filed_at,
                reason_code,
                customer_statement,
                status
            FROM disputes
            WHERE dispute_id = ?
        """

        return self.db.fetch_one(query, (dispute_id,))

    def get_by_transaction_id(self, txn_id):
        query = """
            SELECT
                dispute_id,
                txn_id,
                filed_at,
                reason_code,
                customer_statement,
                status
            FROM disputes
            WHERE txn_id = ?
            ORDER BY filed_at DESC
        """

        return self.db.fetch_all(query, (txn_id,))

    def get_by_account_id(self, account_id):
        query = """
            SELECT
                d.dispute_id,
                d.txn_id,
                d.filed_at,
                d.reason_code,
                d.customer_statement,
                d.status
            FROM disputes d
            JOIN transactions t
                ON d.txn_id = t.txn_id
            WHERE t.account_id = ?
            ORDER BY d.filed_at DESC
        """

        return self.db.fetch_all(query, (account_id,))