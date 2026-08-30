# repositories/alert_repository.py

class AlertRepository:

    def __init__(self, db):
        self.db = db

    def get_by_alert_id(self, alert_id):
        query = """
            SELECT
                alert_id,
                account_id,
                rule_id,
                triggered_at,
                severity,
                trigger_txn_id,
                status
            FROM alerts
            WHERE alert_id = ?
        """

        return self.db.fetch_one(query, (alert_id,))

    def get_by_account_id(self, account_id):
        query = """
            SELECT
                alert_id,
                account_id,
                rule_id,
                triggered_at,
                severity,
                trigger_txn_id,
                status
            FROM alerts
            WHERE account_id = ?
            ORDER BY triggered_at
        """

        return self.db.fetch_all(query, (account_id,))

    def get_open_by_account_id(self, account_id):
        query = """
            SELECT
                alert_id,
                account_id,
                rule_id,
                triggered_at,
                severity,
                trigger_txn_id,
                status
            FROM alerts
            WHERE account_id = ?
              AND status = 'open'
            ORDER BY triggered_at
        """

        return self.db.fetch_all(query, (account_id,))

    def get_all_open(self):
        query = """
            SELECT
                alert_id,
                account_id,
                rule_id,
                triggered_at,
                severity,
                trigger_txn_id,
                status
            FROM alerts
            WHERE status = 'open'
            ORDER BY triggered_at
        """

        return self.db.fetch_all(query)

    def get_distinct_account_ids(self):
        query = """
            SELECT DISTINCT account_id
            FROM alerts
            WHERE status = 'open'
            ORDER BY account_id
        """

        rows = self.db.fetch_all(query)

        return [row["account_id"] for row in rows]

    def count_by_rule(self):
        query = """
            SELECT
                r.rule_id,
                r.name,
                COUNT(*) AS fired
            FROM alerts a
            JOIN rules r ON a.rule_id = r.rule_id
            GROUP BY r.rule_id, r.name
            ORDER BY fired DESC
        """

        return self.db.fetch_all(query)