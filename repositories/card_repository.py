# repositories/card_repository.py

class CardRepository:

    def __init__(self, db):
        self.db = db

    def get_by_id(self, card_id):
        query = """
            SELECT
                card_id,
                account_id,
                last4,
                issued_date,
                status
            FROM cards
            WHERE card_id = ?
        """

        return self.db.fetch_one(query, (card_id,))

    def get_by_account_id(self, account_id):
        query = """
            SELECT
                card_id,
                account_id,
                last4,
                issued_date,
                status
            FROM cards
            WHERE account_id = ?
            ORDER BY issued_date
        """

        return self.db.fetch_all(query, (account_id,))