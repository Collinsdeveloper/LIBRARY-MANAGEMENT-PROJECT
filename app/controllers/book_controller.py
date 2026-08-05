from flask_restful import Resource, request
from ..models.models import *
from ..schemas.schemas import CategorySchema, BookSchema, BorrowRecordSchema
from .user_controller import current_identity, staff_identity
from datetime import datetime


def paginate(query, serializer):
    """Return a bounded, metadata-rich page from a SQLAlchemy query."""
    page = max(request.args.get('page', 1, type=int) or 1, 1)
    per_page = min(max(request.args.get('per_page', 10, type=int) or 10, 10), 100)
    result = query.paginate(page=page, per_page=per_page, error_out=False)
    return {
        'items': [serializer(item) for item in result.items],
        'pagination': {
            'page': result.page,
            'per_page': result.per_page,
            'total': result.total,
            'pages': result.pages,
            'has_next': result.has_next,
            'has_prev': result.has_prev,
        }
    }

class CategoryView(Resource):
    def get(self, category_id):
        if category_id == 0:
            categories = Category.query.order_by(Category.category_id)
            return paginate(categories, CategorySchema.dump), 200
        category = Category.query.get(category_id)
        if not category:
            return {'message': 'Category not found'}, 404
        return CategorySchema.dump(category), 200

class CreateCategory(Resource):
    def post(self):
        _, error = staff_identity()
        if error:
            return error
        data = request.get_json()
        name = data.get('name')
        description = data.get('description')

        if not name:
            return {'message': 'Missing required field: name'}, 400

        existing_category = Category.query.filter_by(name=name).first()
        if existing_category:
            return {'message': 'Category with this name already exists'}, 400

        new_category = Category(name=name, description=description)
        db.session.add(new_category)
        db.session.commit()

        return CategorySchema.dump(new_category), 201

class EditCategory(Resource):
    def put(self, category_id):
        _, error = staff_identity()
        if error:
            return error
        data = request.get_json()
        category = Category.query.get(category_id)
        if not category:
            return {'message': 'Category not found'}, 404

        category.name = data.get('name', category.name)
        category.description = data.get('description', category.description)

        db.session.commit()

        return CategorySchema.dump(category), 200

class DeleteCategory(Resource):
    def delete(self, category_id):
        _, error = staff_identity()
        if error:
            return error
        category = Category.query.get(category_id)
        if not category:
            return {'message': 'Category not found'}, 404

        db.session.delete(category)
        db.session.commit()

        return {'message': 'Category deleted successfully'}, 200

class BookView(Resource):
    def get(self, book_id):
        if book_id == 0:
            books = Book.query.order_by(Book.book_id)
            return paginate(books, BookSchema.dump), 200
        book = Book.query.get(book_id)
        if not book:
            return {'message': 'Book not found'}, 404
        return BookSchema.dump(book), 200

class CreateBook(Resource):
    def post(self):
        _, error = staff_identity()
        if error:
            return error
        data = request.get_json()
        title = data.get('title')
        author = data.get('author')
        publication_year = data.get('publication_year')
        category_id = data.get('category_id')

        if not title or not author or not publication_year or not category_id:
            return {'message': 'Missing required fields'}, 400

        existing_book = Book.query.filter_by(title=title, author=author).first()
        if existing_book:
            return {'message': 'Book with this title and author already exists'}, 400

        new_book = Book(title=title, author=author, publication_year=publication_year, category_id=category_id)
        db.session.add(new_book)
        db.session.commit()

        return BookSchema.dump(new_book), 201

class EditBook(Resource):
    def put(self, book_id):
        _, error = staff_identity()
        if error:
            return error
        data = request.get_json()
        book = Book.query.get(book_id)
        if not book:
            return {'message': 'Book not found'}, 404

        book.title = data.get('title', book.title)
        book.author = data.get('author', book.author)
        book.publication_year = data.get('publication_year', book.publication_year)
        book.category_id = data.get('category_id', book.category_id)

        db.session.commit()

        return BookSchema.dump(book), 200

class DeleteBook(Resource):
    def delete(self, book_id):
        _, error = staff_identity()
        if error:
            return error
        book = Book.query.get(book_id)
        if not book:
            return {'message': 'Book not found'}, 404

        db.session.delete(book)
        db.session.commit()

        return {'message': 'Book deleted successfully'}, 200

class BorrowRecordView(Resource):
    def get(self, record_id):
        token_payload, error = current_identity()
        if error:
            return error
        is_student = str(token_payload.get('role', '')).lower() == 'student'
        user_id = token_payload.get('user_id')
        try:
            user_id = int(user_id)
        except (TypeError, ValueError):
            pass
        if record_id == 0:
            records = BorrowRecord.query.order_by(BorrowRecord.record_id)
            if is_student:
                records = records.filter(BorrowRecord.user_id == user_id)
            return paginate(records, BorrowRecordSchema.dump), 200
        record = BorrowRecord.query.get(record_id)
        if not record:
            return {'message': 'Borrow record not found'}, 404
        if is_student and record.user_id != user_id:
            return {'message': 'You can only view your own borrowing history'}, 403
        return BorrowRecordSchema.dump(record), 200

class CreateBorrowRecord(Resource):
    def post(self):
        token_payload, error = current_identity()
        if error:
            return error

        is_student = str(token_payload.get('role', '')).lower() == 'student'
        if not is_student and str(token_payload.get('role', '')).lower() not in ('admin', 'librarian'):
            return {'message': 'Librarian or admin privileges are required'}, 403

        data = request.get_json() or {}
        book_id = data.get('book_id')
        borrow_date = data.get('borrow_date')
        return_date = data.get('return_date') or None

        if book_id is not None:
            try:
                book_id = int(book_id)
            except (TypeError, ValueError):
                book_id = None

        if is_student:
            try:
                user_id = int(token_payload['user_id'])
            except (TypeError, ValueError):
                user_id = token_payload['user_id']
            if data.get('user_id') and int(data.get('user_id')) != user_id:
                return {'message': 'Students may only borrow books for themselves'}, 403
        else:
            user_id = data.get('user_id')
            if user_id is not None:
                try:
                    user_id = int(user_id)
                except (TypeError, ValueError):
                    user_id = None

        if is_student:
            user_id = token_payload['user_id']

        if not user_id or not book_id or not borrow_date:
            return {'message': 'Missing required fields'}, 400

        if return_date:
            try:
                borrow_dt = datetime.fromisoformat(borrow_date)
                return_dt = datetime.fromisoformat(return_date)
            except ValueError:
                return {'message': 'Invalid date format'}, 400
            if return_dt < borrow_dt:
                return {'message': 'Return date cannot be before borrow date'}, 400
        else:
            try:
                datetime.fromisoformat(borrow_date)
            except ValueError:
                return {'message': 'Invalid date format'}, 400

        existing_record = BorrowRecord.query.filter_by(
            user_id=user_id,
            book_id=book_id,
            borrow_date=borrow_date,
        ).first()
        if existing_record:
            return {'message': 'This borrow record already exists'}, 400

        active_record = BorrowRecord.query.filter_by(
            user_id=user_id,
            book_id=book_id,
            return_date=None,
        ).first()
        if active_record:
            return {'message': 'This book is already borrowed by you and not yet returned'}, 400

        new_record = BorrowRecord(user_id=user_id, book_id=book_id, borrow_date=borrow_date, return_date=return_date)
        db.session.add(new_record)
        db.session.commit()

        return BorrowRecordSchema.dump(new_record), 201

class EditBorrowRecord(Resource):
    def put(self, record_id):
        _, error = staff_identity()
        if error:
            return error
        data = request.get_json()
        record = BorrowRecord.query.get(record_id)
        if not record:
            return {'message': 'Borrow record not found'}, 404

        record.user_id = data.get('user_id', record.user_id)
        record.book_id = data.get('book_id', record.book_id)
        record.borrow_date = data.get('borrow_date', record.borrow_date)
        record.return_date = data.get('return_date', record.return_date)

        db.session.commit()

        return BorrowRecordSchema.dump(record), 200

class DeleteBorrowRecord(Resource):
    def delete(self, record_id):
        _, error = staff_identity()
        if error:
            return error
        record = BorrowRecord.query.get(record_id)
        if not record:
            return {'message': 'Borrow record not found'}, 404

        db.session.delete(record)
        db.session.commit()

        return {'message': 'Borrow record deleted successfully'}, 200
