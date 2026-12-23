import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""

    user_id = session["user_id"]

    # Get all stocks owned by the user
    stocks = db.execute(
        """
        SELECT symbol, SUM(shares) AS shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING SUM(shares) > 0
        """,
        user_id
    )

    # Get current stock prices
    for stock in stocks:
        quote = lookup(stock["symbol"])

        if quote is None:
            return apology("could not retrieve stock price")

        stock["name"] = quote["name"]
        stock["price"] = quote["price"]
        stock["total"] = stock["shares"] * stock["price"]

    # Get user's available cash
    cash = db.execute(
        "SELECT cash FROM users WHERE id = ?",
        user_id
    )[0]["cash"]

    return render_template("index.html", stocks=stocks, cash=cash)

@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock."""

    if request.method == "POST":

        symbol = request.form.get("symbol")
        shares = request.form.get("shares")

        if symbol:
            symbol = symbol.strip().upper()

        if not symbol:
            return apology("must provide symbol")

        if not shares:
            return apology("must provide number of shares")

        try:
            shares = int(shares)
        except ValueError:
            return apology("shares must be a whole number")

        if shares <= 0:
            return apology("shares must be positive")

        stock = lookup(symbol)

        if stock is None:
            return apology("invalid symbol")

        user_id = session["user_id"]

        cash = db.execute(
            "SELECT cash FROM users WHERE id = ?",
            user_id
        )[0]["cash"]

        total_cost = stock["price"] * shares

        if total_cost > cash:
            return apology("not enough cash")

        db.execute(
            "UPDATE users SET cash = cash - ? WHERE id = ?",
            total_cost, user_id
        )

        db.execute(
            "INSERT INTO transactions (user_id, symbol, shares, price) VALUES (?, ?, ?, ?)",
            user_id, stock["symbol"], shares, stock["price"]
        )

        return redirect("/")
    return render_template("buy.html")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""

    user_id = session["user_id"]

    transactions = db.execute(
        """
        SELECT symbol, shares, price, transacted
        FROM transactions
        WHERE user_id = ?
        ORDER BY transacted DESC
        """,
        user_id
    )

    for transaction in transactions:
        transaction["total"] = abs(transaction["shares"]) * transaction["price"]

    return render_template("history.html", transactions=transactions)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""

    if request.method == "POST":
        symbol = request.form.get("symbol")

        if not symbol:
            return apology("must provide symbol")

        stock = lookup(symbol)

        if stock is None:
            return apology("invalid symbol")

        return render_template("quoted.html", stock=stock)

    return render_template("quote.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username:
            return apology("must provide username", 400)

        if not password:
            return apology("must provide password", 400)

        if not confirmation:
            return apology("must confirm password", 400)

        if password != confirmation:
            return apology("passwords must match", 400)

        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", username
        )

        if len(rows) > 0:
            return apology("username already exists", 400)

        hash = generate_password_hash(password)

        db.execute(
            "INSERT INTO users (username, hash) VALUES (?, ?)",
            username, hash
        )

        return redirect("/login")

    else:
        return render_template("register.html")

@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""

    user_id = session["user_id"]

    if request.method == "POST":

        symbol = request.form.get("symbol")
        shares = request.form.get("shares")

        if not symbol:
            return apology("must select a stock")

        if not shares:
            return apology("must provide number of shares")

        try:
            shares = int(shares)
        except ValueError:
            return apology("shares must be a whole number")

        if shares <= 0:
            return apology("shares must be positive")

        symbol = symbol.strip().upper()

        # Check how many shares the user owns
        rows = db.execute(
            """
            SELECT SUM(shares) AS total_shares
            FROM transactions
            WHERE user_id = ? AND symbol = ?
            """,
            user_id, symbol
        )

        owned = rows[0]["total_shares"] or 0

        if shares > owned:
            return apology("you do not own enough shares")

        # Get current stock price
        stock = lookup(symbol)

        if stock is None:
            return apology("invalid symbol")

        total_sale = stock["price"] * shares

        # Add sale amount to user's cash
        db.execute(
            "UPDATE users SET cash = cash + ? WHERE id = ?",
            total_sale, user_id
        )

        # Record sale as negative shares
        db.execute(
            """
            INSERT INTO transactions (user_id, symbol, shares, price)
            VALUES (?, ?, ?, ?)
            """,
            user_id, symbol, -shares, stock["price"]
        )

        return redirect("/")

    else:

        stocks = db.execute(
            """
            SELECT symbol
            FROM transactions
            WHERE user_id = ?
            GROUP BY symbol
            HAVING SUM(shares) > 0
            """,
            user_id
        )

        return render_template("sell.html", stocks=stocks)
