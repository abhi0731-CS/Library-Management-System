import psycopg2
from psycopg2 import Error
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "library_secret_key"  # Required for flash messages

# Synonym Map for Smart Searching
SYNONYM_MAP = {
    "dbms": "database management system",
    "maths": "mathematics",
    "ai": "artificial intelligence",
    "ml": "machine learning",
    "os": "operating system",
    "ds": "data structures"
}

def connect_db():
    return psycopg2.connect(
        dbname="library_management",
        user="abhishek"
    )

@app.route('/')
def index():
    conn = None
    books = []
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM books ORDER BY book_id ASC")
        books = cur.fetchall()
    except Error as e:
        flash(f"Database Error: {e}", "error")
    finally:
        if conn: conn.close()
    return render_template('index.html', books=books)

@app.route('/add', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        category = request.form.get('category', '').strip()
        publisher = request.form.get('publisher', '').strip()
        isbn = request.form.get('isbn', '').strip()
        quantity_str = request.form.get('quantity', '').strip()
        shelf_no = request.form.get('shelf_no', '').strip()

        if not title or not isbn or not quantity_str:
            flash("Title, ISBN, and Quantity are mandatory!", "error")
            return redirect(url_for('add_book'))

        try:
            quantity = int(quantity_str)
            conn = connect_db()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO books (title, author, category, publisher, isbn, quantity, shelf_no)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (title, author, category, publisher, isbn, quantity, shelf_no))
            conn.commit()
            conn.close()
            flash("Book successfully added to library!", "success")
            return redirect(url_for('index'))
        except ValueError:
            flash("Quantity must be a valid number!", "error")
        except Error as e:
            flash(f"Database Error: {e}", "error")

    return render_template('add.html')

@app.route('/search', methods=['GET'])
def search_book():
    raw_keyword = request.args.get('query', '').strip().lower()
    books = []
    
    if raw_keyword:
        words = raw_keyword.split()
        processed_words = [SYNONYM_MAP.get(word, word) for word in words]
        expanded_query = " ".join(processed_words)
        
        conn = None
        try:
            conn = connect_db()
            cur = conn.cursor()
            
            # Note the escaped '%%' for pg_trgm matching
            query = """
                SELECT *, 
                       similarity(title || ' ' || author || ' ' || category || ' ' || publisher || ' ' || isbn, %s) AS score
                FROM books
                WHERE 
                    (title || ' ' || author || ' ' || category || ' ' || publisher || ' ' || isbn) %% %s
                    OR title ILIKE %s
                    OR author ILIKE %s
                    OR category ILIKE %s
                    OR publisher ILIKE %s
                    OR isbn ILIKE %s
                ORDER BY score DESC, title ASC
            """
            substring_match = f"%{expanded_query}%"
            cur.execute(query, (expanded_query, expanded_query, substring_match, substring_match, substring_match, substring_match, substring_match))
            books = cur.fetchall()
        except Error as e:
            flash(f"Search Query Error: {e}", "error")
        finally:
            if conn: conn.close()
            
    return render_template('search.html', books=books, raw_keyword=raw_keyword)

@app.route('/manage', methods=['GET', 'POST'])
def manage_book():
    book_id = request.args.get('book_id') or request.form.get('book_id')
    book = None
    
    conn = connect_db()
    cur = conn.cursor()

    if book_id:
        try:
            cur.execute("SELECT * FROM books WHERE book_id = %s", (int(book_id),))
            book = cur.fetchone()
            if not book:
                flash(f"No book found with ID {book_id}", "error")
        except ValueError:
            flash("Book ID must be an integer!", "error")

    if request.method == 'POST' and book:
        action = request.form.get('action')
        if action == 'update':
            new_qty = request.form.get('quantity')
            try:
                cur.execute("UPDATE books SET quantity = %s WHERE book_id = %s", (int(new_qty), int(book_id)))
                conn.commit()
                flash("Quantity updated successfully!", "success")
                return redirect(url_for('index'))
            except ValueError:
                flash("Quantity must be an integer!", "error")
        elif action == 'delete':
            cur.execute("DELETE FROM books WHERE book_id = %s", (int(book_id),))
            conn.commit()
            flash("Book successfully removed!", "success")
            return redirect(url_for('index'))

    conn.close()
    return render_template('manage.html', book=book, book_id=book_id)

if __name__ == '__main__':
    app.run(debug=True)
