import unittest
from app import create_app
from greatflow.models import db, User

class GreatFlowTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_index_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Automate Your Workflow', response.data)

    def test_user_creation(self):
        with self.app.app_context():
            user = User(email='test@example.com', name='Test User')
            db.session.add(user)
            db.session.commit()

            queried_user = User.query.filter_by(email='test@example.com').first()
            self.assertIsNotNone(queried_user)
            self.assertEqual(queried_user.name, 'Test User')
            self.assertEqual(queried_user.credits, 100)

if __name__ == '__main__':
    unittest.main()
