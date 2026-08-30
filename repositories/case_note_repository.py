# repositories/case_note_repository.py

class CaseNoteRepository:

    def __init__(self, db):
        self.db = db

    def get_by_customer_id(self, customer_id):
        query = """
            SELECT
                note_id,
                customer_id,
                created_at,
                author,
                channel,
                note
            FROM case_notes
            WHERE customer_id = ?
            ORDER BY created_at DESC
        """

        return self.db.fetch_all(query, (customer_id,))

    def get_by_account_id(self, account_id):
        query = """
            SELECT
                n.note_id,
                n.customer_id,
                n.created_at,
                n.author,
                n.channel,
                n.note
            FROM case_notes n
            JOIN accounts a
                ON a.customer_id = n.customer_id
            WHERE a.account_id = ?
            ORDER BY n.created_at DESC
        """

        return self.db.fetch_all(query, (account_id,))