from flask_bcrypt import Bcrypt
from app import create_app, db
from app.models.models import *

app = create_app()
app.app_context().push()
bcrypt = Bcrypt(app)

class Seed:
    @staticmethod
    def seed_data():
        # Create sample users
        #check if users already exist to avoid duplicate entries

        user_dict1 = {
            'active': 'active',
            'email': 'admin@library.com',
            'password_hash': Bcrypt().generate_password_hash('admin123').decode('utf-8'),
            'role': 'Admin'
        }
        user_dict2 = {
            'active': 'active',
            'email': 'librarian@library.com',
            'password_hash': Bcrypt().generate_password_hash('librarian123').decode('utf-8'),
            'role': 'librarian'
        }
        user_dict3 = {
            'active': 'active',
            'email': 'student1@library.com',
            'password_hash': Bcrypt().generate_password_hash('student123').decode('utf-8'),
            'role': 'student'
        }
        user_dict4 = {
            'active': 'active',
            'email': 'student2@library.com',
            'password_hash': Bcrypt().generate_password_hash('student123').decode('utf-8'),
            'role': 'student'
        }
        user_list = [user_dict1, user_dict2, user_dict3, user_dict4]
        for user_dict in user_list:
            existing_user = User.query.filter_by(email=user_dict['email']).first()
            if existing_user:
                print(f"User with email {user_dict['email']} already exists. Skipping seeding.")
                continue
            user = User(status=user_dict['active'], email=user_dict['email'], password_hash=user_dict['password_hash'], role=user_dict['role'])
            db.session.add(user)
            db.session.commit()

    def seed_user_profiles(self):
        # Create sample user profiles
        user1 = User.query.filter_by(email='admin@library.com').first()
        user2 = User.query.filter_by(email='librarian@library.com').first()
        user3 = User.query.filter_by(email='student1@library.com').first()
        user4 = User.query.filter_by(email='student2@library.com').first()

        # User 1
        if not UserProfile.query.filter_by(user_id=user1.user_id).first():
            profile1 = UserProfile(
                user_id=user1.user_id,
                first_name='Admin',
                last_name='User',
                date_of_birth='1990-01-01',
                address='123 Main St',
                phone_number='1234567890'
            )
            db.session.add(profile1)
        else:
            print(f"Profile for {user1.email} already exists. Skipping.")

        # User 2
        if not UserProfile.query.filter_by(user_id=user2.user_id).first():
            profile2 = UserProfile(
                user_id=user2.user_id,
                first_name='Jane',
                last_name='Smith',
                date_of_birth='1992-02-02',
                address='456 Elm St',
                phone_number='0987654321'
            )
            db.session.add(profile2)
        else:
            print(f"Profile for {user2.email} already exists. Skipping.")

        # User 3
        if not UserProfile.query.filter_by(user_id=user3.user_id).first():
            profile3 = UserProfile(
                user_id=user3.user_id,
                first_name='Janet',
                last_name='Student',
                date_of_birth='1985-03-03',
                address='789 Oak St',
                phone_number='5555555555'
            )
            db.session.add(profile3)
        else:
            print(f"Profile for {user3.email} already exists. Skipping.")

        # User 4
        if not UserProfile.query.filter_by(user_id=user4.user_id).first():
            profile4 = UserProfile(
                user_id=user4.user_id,
                first_name='Alice',
                last_name='Johnson',
                date_of_birth='1995-04-04',
                address='321 Pine St',
                phone_number='1112223333'
            )
            db.session.add(profile4)
        else:
            print(f"Profile for {user4.email} already exists. Skipping.")

        db.session.commit()

    def seed_categories(self):
        # Create sample categories
        categories = [
            {"name": "Fiction", "description": "Fictional books"},
            {"name": "Non-Fiction", "description": "Non-fictional books"},
            {"name": "Science", "description": "Scientific books"}
        ]

        for category_data in categories:
            existing_category = Category.query.filter_by(name=category_data['name']).first()
            if existing_category:
                print(f"Category '{category_data['name']}' already exists. Skipping seeding.")
                continue
            category = Category(name=category_data['name'], description=category_data['description'])
            db.session.add(category)
        db.session.commit()

    def seed_books(self):
        # Create sample books
        fiction_category = Category.query.filter_by(name='Fiction').first()
        non_fiction_category = Category.query.filter_by(name='Non-Fiction').first()
        science_category = Category.query.filter_by(name='Science').first()

        books = [
            {"title": "Game of Thrones", "author": "George R.R. Martin", "publication_year": 1996, "category_id": fiction_category.category_id},
            {"title": "Assassin's Creed", "author": "James Mwangi", "publication_year": 1960, "category_id": fiction_category.category_id},
            {"title": "A Brief History of Time", "author": "Stephen Hawking", "publication_year": 1988, "category_id": science_category.category_id},
            {"title": "Gifted Hands", "author": "Ben Carson", "publication_year": 2011, "category_id": non_fiction_category.category_id}
        ]

        for book_data in books:
            existing_book = Book.query.filter_by(title=book_data['title']).first()
            if existing_book:
                print(f"Book '{book_data['title']}' already exists. Skipping seeding.")
                continue
            book = Book(title=book_data['title'], author=book_data['author'], publication_year=book_data['publication_year'], category_id=book_data['category_id'])
            db.session.add(book)
        db.session.commit()

    def seed_borrow_records(self):
        # Create sample borrow records
        borrower1 = User.query.filter_by(email='student1@library.com').first()
        borrower2 = User.query.filter_by(email='student2@library.com').first()

        borrow_records = [
            {"user_id": borrower1.user_id, "book_id": 1, "borrow_date": "2026-01-01", "return_date": "2026-01-15"},
            {"user_id": borrower2.user_id, "book_id": 3, "borrow_date": "2026-02-01", "return_date": "2026-02-15"}
        ]

        for record_data in borrow_records:
            existing_record = BorrowRecord.query.filter_by(user_id=record_data['user_id'], book_id=record_data['book_id']).first()
            if existing_record:
                print(f"Borrow record for user {record_data['user_id']} and book {record_data['book_id']} already exists. Skipping seeding.")
                continue
            record = BorrowRecord(user_id=record_data['user_id'], book_id=record_data['book_id'], borrow_date=record_data['borrow_date'], return_date=record_data['return_date'])
            db.session.add(record)
        db.session.commit()



user_seeds = Seed()
user_seeds.seed_data()
user_seeds.seed_user_profiles()
user_seeds.seed_categories()
user_seeds.seed_books()
user_seeds.seed_borrow_records()

print("Sample users seeded successfully.")