from flask import Flask, render_template, request, redirect, url_for 
from database import get_connection

app = Flask(__name__)


@app.route("/")
def dashboard():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM Book")
    total_books = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Member")
    total_members = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM Loan
        WHERE Return_Date IS NULL
    """)
    borrowed_books = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM Book
        WHERE Status = 'Available'
    """)
    available_books = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM Loan
        WHERE Return_Date IS NULL
        AND Due_Date < CURDATE()
    """)
    overdue_books = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return render_template(
        "dashboard.html",
        total_books=total_books,
        total_members=total_members,
        borrowed_books=borrowed_books,
        available_books=available_books,
        overdue_books=overdue_books
    )


@app.route("/books")
def books():
    search = request.args.get("search", "")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM Book
        WHERE Title LIKE %s
           OR Author LIKE %s
           OR Category LIKE %s
        ORDER BY Book_ID DESC
    """, (
        f"%{search}%",
        f"%{search}%",
        f"%{search}%"
    ))

    book_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "books.html",
        books=book_list,
        search=search
    )

@app.route("/members")
def members():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM Member
        ORDER BY Member_ID DESC
    """)

    member_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "members.html",
        members=member_list
    )

@app.route("/add_member", methods=["GET", "POST"])
def add_member():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone_number = request.form["phone_number"]
        address = request.form["address"]

        connection = get_connection()
        cursor = connection.cursor()

        sql = """
            INSERT INTO Member
            (Name, Email, Phone_number, Address)
            VALUES (%s, %s, %s, %s)
        """

        values = (
            name,
            email or None,
            phone_number or None,
            address or None
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("members"))

    return render_template("add_member.html")

@app.route("/edit_member/<int:member_id>", methods=["GET", "POST"])
def edit_member(member_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone_number = request.form["phone_number"]
        address = request.form["address"]

        sql = """
            UPDATE Member
            SET Name = %s,
                Email = %s,
                Phone_number = %s,
                Address = %s
            WHERE Member_ID = %s
        """

        values = (
            name,
            email or None,
            phone_number or None,
            address or None,
            member_id
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("members"))

    cursor.execute(
        "SELECT * FROM Member WHERE Member_ID = %s",
        (member_id,)
    )

    member = cursor.fetchone()

    cursor.close()
    connection.close()

    if member is None:
        return "Member not found", 404

    return render_template("edit_member.html", member=member)


@app.route("/staff")
def staff():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM Staff
        ORDER BY Staff_ID DESC
    """)

    staff_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "staff.html",
        staff=staff_list
    )

@app.route("/loans")
def loans():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
    SELECT
        Loan.*,
        Member.Name AS Member_Name,
        Book.Title AS Book_Title,
        Staff.Name AS Staff_Name,

        CASE
            WHEN Loan.Return_Date IS NOT NULL THEN 'Returned'
            WHEN Loan.Due_Date < CURDATE() THEN 'Overdue'
            ELSE 'Active'
        END AS Loan_Status

    FROM Loan

    JOIN Member
        ON Loan.Member_ID = Member.Member_ID

    JOIN Book
        ON Loan.Book_ID = Book.Book_ID

    JOIN Staff
        ON Loan.Staff_ID = Staff.Staff_ID

    ORDER BY Loan.Loan_ID DESC
""")
    
    loan_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "loans.html",
        loans=loan_list
    )

@app.route("/add_book", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form["title"]
        isbn = request.form["isbn"]
        author = request.form["author"]
        publisher = request.form["publisher"]
        publication_year = request.form["publication_year"]
        category = request.form["category"]
        status = request.form["status"]

        connection = get_connection()
        cursor = connection.cursor()

        sql = """
            INSERT INTO Book
            (Title, ISBN, Author, Publisher, Publication_year, Category, Status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            title,
            isbn,
            author,
            publisher,
            publication_year or None,
            category,
            status
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("books"))

    return render_template("add_book.html")

@app.route("/edit_book/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        title = request.form["title"]
        isbn = request.form["isbn"]
        author = request.form["author"]
        publisher = request.form["publisher"]
        publication_year = request.form["publication_year"]
        category = request.form["category"]
        status = request.form["status"]

        sql = """
            UPDATE Book
            SET Title = %s,
                ISBN = %s,
                Author = %s,
                Publisher = %s,
                Publication_year = %s,
                Category = %s,
                Status = %s
            WHERE Book_ID = %s
        """

        values = (
            title,
            isbn,
            author,
            publisher,
            publication_year or None,
            category,
            status,
            book_id
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("books"))

    cursor.execute(
        "SELECT * FROM Book WHERE Book_ID = %s",
        (book_id,)
    )

    book = cursor.fetchone()

    cursor.close()
    connection.close()

    if book is None:
        return "Book not found", 404

    return render_template("edit_book.html", book=book)

@app.route("/delete_book/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM Book WHERE Book_ID = %s",
        (book_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("books"))

@app.route("/delete_member/<int:member_id>", methods=["POST"])
def delete_member(member_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM Member WHERE Member_ID = %s",
        (member_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("members"))

@app.route("/add_staff", methods=["GET", "POST"])
def add_staff():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone_number = request.form["phone_number"]

        connection = get_connection()
        cursor = connection.cursor()

        sql = """
            INSERT INTO Staff (Name, Email, Phone_number)
            VALUES (%s, %s, %s)
        """

        values = (
            name,
            email or None,
            phone_number or None
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("staff"))

    return render_template("add_staff.html")

@app.route("/edit_staff/<int:staff_id>", methods=["GET", "POST"])
def edit_staff(staff_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone_number = request.form["phone_number"]

        sql = """
            UPDATE Staff
            SET Name = %s,
                Email = %s,
                Phone_number = %s
            WHERE Staff_ID = %s
        """

        values = (
            name,
            email or None,
            phone_number or None,
            staff_id
        )

        cursor.execute(sql, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("staff"))

    cursor.execute(
        "SELECT * FROM Staff WHERE Staff_ID = %s",
        (staff_id,)
    )

    staff_member = cursor.fetchone()

    cursor.close()
    connection.close()

    if staff_member is None:
        return "Staff member not found", 404

    return render_template("edit_staff.html", staff=staff_member)

@app.route("/delete_staff/<int:staff_id>", methods=["POST"])
def delete_staff(staff_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM Staff WHERE Staff_ID = %s",
        (staff_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("staff"))

@app.route("/borrow_book", methods=["GET", "POST"])
def borrow_book():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        member_id = request.form["member_id"]
        book_id = request.form["book_id"]
        staff_id = request.form["staff_id"]
        due_date = request.form["due_date"]

        cursor.execute(
            "SELECT Status FROM Book WHERE Book_ID = %s",
            (book_id,)
        )
        book = cursor.fetchone()

        if book is None or book["Status"] != "Available":
            cursor.close()
            connection.close()
            return "Book is not available", 400

        sql = """
            INSERT INTO Loan
            (Member_ID, Book_ID, Staff_ID, Loan_Date, Due_Date, Return_Date)
            VALUES (%s, %s, %s, CURDATE(), %s, NULL)
        """

        values = (
            member_id,
            book_id,
            staff_id,
            due_date
        )

        cursor.execute(sql, values)

        cursor.execute(
            "UPDATE Book SET Status = 'Borrowed' WHERE Book_ID = %s",
            (book_id,)
        )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("loans"))

    cursor.execute("""
        SELECT Member_ID, Name
        FROM Member
        ORDER BY Name
    """)
    member_list = cursor.fetchall()

    cursor.execute("""
        SELECT Book_ID, Title
        FROM Book
        WHERE Status = 'Available'
        ORDER BY Title
    """)
    book_list = cursor.fetchall()

    cursor.execute("""
        SELECT Staff_ID, Name
        FROM Staff
        ORDER BY Name
    """)
    staff_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "borrow_book.html",
        members=member_list,
        books=book_list,
        staff=staff_list
    )

@app.route("/return_book/<int:loan_id>", methods=["POST"])
def return_book(loan_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT Book_ID
        FROM Loan
        WHERE Loan_ID = %s
          AND Return_Date IS NULL
    """, (loan_id,))

    loan = cursor.fetchone()

    if loan is None:
        cursor.close()
        connection.close()
        return "Loan not found or book already returned", 404

    book_id = loan["Book_ID"]

    cursor.execute("""
        UPDATE Loan
        SET Return_Date = CURDATE()
        WHERE Loan_ID = %s
          AND Return_Date IS NULL
    """, (loan_id,))

    cursor.execute("""
        UPDATE Book
        SET Status = 'Available'
        WHERE Book_ID = %s
    """, (book_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("loans"))



if __name__ == "__main__":
    app.run(debug=True)