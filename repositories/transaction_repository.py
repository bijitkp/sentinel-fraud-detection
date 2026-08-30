# repositories/transaction_repository.py

class TransactionRepository:

    def __init__(self, db):
        self.db = db

    def get_by_id(self, txn_id):
        query = """
            SELECT
                txn_id,
                account_id,
                card_id,
                merchant_id,
                device_id,
                ts,
                amount,
                channel,
                ip_country,
                auth_result
            FROM transactions
            WHERE txn_id = ?
        """

        return self.db.fetch_one(query, (txn_id,))

    def get_by_account_id(self, account_id):
        query = """
            SELECT
                txn_id,
                account_id,
                card_id,
                merchant_id,
                device_id,
                ts,
                amount,
                channel,
                ip_country,
                auth_result
            FROM transactions
            WHERE account_id = ?
            ORDER BY ts DESC
        """

        return self.db.fetch_all(query, (account_id,))

    def get_recent_by_account_id(self, account_id, limit=20):
        query = """
            SELECT
                txn_id,
                account_id,
                card_id,
                merchant_id,
                device_id,
                ts,
                amount,
                channel,
                ip_country,
                auth_result
            FROM transactions
            WHERE account_id = ?
            ORDER BY ts DESC
            LIMIT ?
        """

        return self.db.fetch_all(query, (account_id, limit))

    def get_by_card_id(self, card_id):
        query = """
            SELECT
                txn_id,
                account_id,
                card_id,
                merchant_id,
                device_id,
                ts,
                amount,
                channel,
                ip_country,
                auth_result
            FROM transactions
            WHERE card_id = ?
            ORDER BY ts DESC
        """

        return self.db.fetch_all(query, (card_id,))

    def get_by_device_id(self, device_id):
        query = """
            SELECT
                txn_id,
                account_id,
                card_id,
                merchant_id,
                device_id,
                ts,
                amount,
                channel,
                ip_country,
                auth_result
            FROM transactions
            WHERE device_id = ?
            ORDER BY ts DESC
        """

        return self.db.fetch_all(query, (device_id,))

    def get_by_account_and_time_range(
        self,
        account_id,
        start_time,
        end_time
    ):
        query = """
            SELECT
                txn_id,
                account_id,
                card_id,
                merchant_id,
                device_id,
                ts,
                amount,
                channel,
                ip_country,
                auth_result
            FROM transactions
            WHERE account_id = ?
              AND ts >= ?
              AND ts <= ?
            ORDER BY ts
        """

        return self.db.fetch_all(
            query,
            (account_id, start_time, end_time)
        )