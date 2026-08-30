# repositories/rule_repository.py

class RuleRepository:

    def __init__(self, db):
        self.db = db

    def get_by_id(self, rule_id):
        query = """
            SELECT
                rule_id,
                name,
                description
            FROM rules
            WHERE rule_id = ?
        """

        return self.db.fetch_one(query, (rule_id,))

    def get_all(self):
        query = """
            SELECT
                rule_id,
                name,
                description
            FROM rules
            ORDER BY rule_id
        """

        return self.db.fetch_all(query)