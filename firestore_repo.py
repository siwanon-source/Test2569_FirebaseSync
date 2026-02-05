import os
import firebase_admin
from firebase_admin import credentials, firestore
from config import COLLECTION

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KEY_PATH = os.path.join(BASE_DIR, "serviceAccountKey.json")

class FirestoreRepo:
    def __init__(self):
        if not firebase_admin._apps:
            cred = credentials.Certificate(KEY_PATH)
            firebase_admin.initialize_app(cred)
        self.db = firestore.client()

    def _doc_id(self, sqlite_id: int) -> str:
        return f"student_{sqlite_id}"

    def upsert_student(self, sqlite_id: int, name: str, age: int, major: str):
        doc_id = self._doc_id(sqlite_id)
        self.db.collection(COLLECTION).document(doc_id).set({
            "sqlite_id": sqlite_id,
            "name": name,
            "age": age,
            "major": major
        }, merge=True)

    def delete_student(self, sqlite_id: int):
        doc_id = self._doc_id(sqlite_id)
        self.db.collection(COLLECTION).document(doc_id).delete()
