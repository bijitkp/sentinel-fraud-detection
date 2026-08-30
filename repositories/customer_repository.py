# repositories/customer_repository.py

class CustomerRepository:

    def __init__(self, db):
        self.db = db

    def get_by_id(self, customer_id):
        query = """
            SELECT
                customer_id,
                full_name,
                email,
                phone,
                signup_date,
                home_country,
                kyc_level,
                segment
            FROM customers
            WHERE customer_id = ?
        """

        return self.db.fetch_one(query, (customer_id,))