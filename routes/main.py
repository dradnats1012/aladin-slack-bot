from flask import Blueprint, render_template, request, session
from services.aladin import call_api, CATEGORIES
from db import get_db

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    data = call_api('ItemList.aspx', {
        'QueryType': 'Bestseller',
        'MaxResults': 20,
        'SearchTarget': 'Book',
    })
    return render_template('index.html', books=data.get('item', []))


@main_bp.route('/search')
def search():
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    books = []
    total = 0
    if query:
        data = call_api('ItemSearch.aspx', {
            'Query': query,
            'MaxResults': 20,
            'Start': page,
            'SearchTarget': 'Book',
        })
        books = data.get('item', [])
        total = data.get('totalResults', 0)
    return render_template('search.html', books=books, query=query, page=page, total=total)


@main_bp.route('/new')
def new_books():
    page = request.args.get('page', 1, type=int)
    data = call_api('ItemList.aspx', {
        'QueryType': 'ItemNewAll',
        'MaxResults': 20,
        'Start': page,
        'SearchTarget': 'Book',
    })
    return render_template('new_books.html', books=data.get('item', []), page=page)


@main_bp.route('/category')
def category():
    cat_id = request.args.get('id', '')
    page = request.args.get('page', 1, type=int)
    books = []
    cat_name = CATEGORIES.get(cat_id, '')
    if cat_id:
        data = call_api('ItemList.aspx', {
            'QueryType': 'Bestseller',
            'CategoryId': cat_id,
            'MaxResults': 20,
            'Start': page,
            'SearchTarget': 'Book',
        })
        books = data.get('item', [])
    return render_template('category.html',
                           books=books, categories=CATEGORIES,
                           selected=cat_id, cat_name=cat_name, page=page)


@main_bp.route('/detail/<isbn>')
def detail(isbn):
    data = call_api('ItemLookUp.aspx', {
        'ItemId': isbn,
        'ItemIdType': 'ISBN13',
        'Cover': 'Big',
    })
    items = data.get('item', [])
    book = items[0] if items else None

    log = None
    if 'user_id' in session and book:
        db = get_db()
        try:
            with db.cursor() as cur:
                cur.execute(
                    "SELECT * FROM reading_logs WHERE user_id=%s AND isbn=%s",
                    (session['user_id'], isbn)
                )
                log = cur.fetchone()
        finally:
            db.close()

    return render_template('detail.html', book=book, log=log)
