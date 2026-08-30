# repositories/merchant_repository.py

class MerchantRepository:

    def __init__(self, db):
        self.db = db

    def get_by_id(self, merchant_id):
        query = """
            SELECT
                merchant_id,
                name,
                category,
                country,
                risk_score
            FROM merchants
            WHERE merchant_id = ?
        """

        return self.db.fetch_one(query, (merchant_id,))

    def get_all(self):
        query = """
            SELECT
                merchant_id,
                name,
                category,
                country,
                risk_score
            FROM merchants
            ORDER BY merchant_id
        """

        return self.db.fetch_all(query)