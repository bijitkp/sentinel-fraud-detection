# repositories/customer_device_repository.py

class CustomerDeviceRepository:

    def __init__(self, db):
        self.db = db

    def get_by_customer_id(self, customer_id):
        query = """
            SELECT
                cd.customer_id,
                cd.device_id,
                cd.first_seen,
                cd.last_seen,
                d.os,
                d.device_type
            FROM customer_devices cd
            JOIN devices d
                ON cd.device_id = d.device_id
            WHERE cd.customer_id = ?
            ORDER BY cd.first_seen
        """

        return self.db.fetch_all(query, (customer_id,))

    def get_by_device_id(self, device_id):
        query = """
            SELECT
                cd.customer_id,
                cd.device_id,
                cd.first_seen,
                cd.last_seen,
                d.os,
                d.device_type
            FROM customer_devices cd
            JOIN devices d
                ON cd.device_id = d.device_id
            WHERE cd.device_id = ?
            ORDER BY cd.customer_id
        """

        return self.db.fetch_all(query, (device_id,))

    def get_customers_sharing_devices(self, customer_id):
        query = """
            SELECT DISTINCT
                cd2.customer_id,
                cd2.device_id
            FROM customer_devices cd1
            JOIN customer_devices cd2
                ON cd1.device_id = cd2.device_id
            WHERE cd1.customer_id = ?
              AND cd2.customer_id != ?
            ORDER BY cd2.customer_id
        """

        return self.db.fetch_all(
            query,
            (customer_id, customer_id)
        )