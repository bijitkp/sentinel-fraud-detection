# repositories/device_repository.py

class DeviceRepository:

    def __init__(self, db):
        self.db = db

    def get_by_id(self, device_id):
        query = """
            SELECT
                device_id,
                os,
                device_type,
                first_seen
            FROM devices
            WHERE device_id = ?
        """

        return self.db.fetch_one(query, (device_id,))

    def get_all(self):
        query = """
            SELECT
                device_id,
                os,
                device_type,
                first_seen
            FROM devices
            ORDER BY device_id
        """

        return self.db.fetch_all(query)