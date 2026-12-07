"""Customer relations: answering customer queries and following up on reviews.

Main tables: customers, orders, reviews, restaurants.
"""

import sqlite3

from db import ask_int


def find_customer(conn):
    """Look up a customer by email address.

    Asks for an email and shows that customer's ID, name, postcode, phone
    and the date they joined. If nobody has that email, says so.
    """
    email = input("Please enter the customer's email: ").strip()
    if not email:
        print("The email address cannot be empty.")
        return

    row = conn.execute(
        """
        SELECT customer_id, name, postcode, phone, joined_date
        FROM customers
        WHERE email = ?;
        """,
        (email,),
    ).fetchone()

    if row is None:
        print(f"No customer was found with email {email}.")
        return

    customer_id, name, postcode, phone, joined_date = row
    print(f"Customer {customer_id}: {name}")
    print(f"  Postcode: {postcode or 'Not provided'}")
    print(f"  Phone: {phone or 'Not provided'}")
    print(f"  Joined: {joined_date or 'Not recorded'}")


def customer_order_history(conn):
    """Show every order a customer has placed.

    Asks for a customer ID. Shows the customer's name, then each order's ID,
    restaurant name, time and status, newest first. If the customer has no
    orders, says so.
    """
    customer_id = ask_int("Please enter the customer ID: ")
    customer = conn.execute(
        "SELECT name FROM customers WHERE customer_id = ?;",
        (customer_id,),
    ).fetchone()

    if customer is None:
        print(f"No customer has ID {customer_id}.")
        return

    print(f"Orders for {customer[0]}:")
    rows = conn.execute(
        """
        SELECT o.order_id, r.name, o.order_time, o.status
        FROM orders o
        JOIN restaurants r ON o.restaurant_id = r.restaurant_id
        WHERE o.customer_id = ?
        ORDER BY o.order_time DESC, o.order_id DESC;
        """,
        (customer_id,),
    ).fetchall()

    if not rows:
        print("  This customer has not placed any orders.")
        return

    for order_id, restaurant, order_time, status in rows:
        print(f"  #{order_id:<6} {restaurant:<25} {order_time}  {status}")


def bad_reviews(conn):
    """List every 1- or 2-star review so the team can follow up.

    Shows the customer's name, the restaurant's name, the rating and the
    comment. Some comments are empty.
    """
    rows = conn.execute(
        """
        SELECT c.name, r.name, rv.rating, rv.comment
        FROM reviews rv
        JOIN orders o ON rv.order_id = o.order_id
        JOIN customers c ON o.customer_id = c.customer_id
        JOIN restaurants r ON o.restaurant_id = r.restaurant_id
        WHERE rv.rating IN (1, 2)
        ORDER BY rv.rating, r.name, c.name;
        """
    ).fetchall()

    if not rows:
        print("There are no 1- or 2-star reviews to follow up.")
        return

    print(f"{len(rows)} review(s) to follow up:")
    for customer, restaurant, rating, comment in rows:
        comment = comment.strip() if comment else ""
        print(f"  {rating} star(s)  {customer} at {restaurant}")
        print(f"    {comment or '(no comment provided)'}")


def average_rating_per_restaurant(conn):
    """Show each restaurant's average review rating.

    Rounds to 1 decimal place, highest first. Restaurants with no reviews
    still appear, marked as having no reviews.
    """
    query = """
        SELECT r.name, ROUND(AVG(rv.rating), 1) AS average_rating
        FROM restaurants r
        LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
        LEFT JOIN reviews rv ON o.order_id = rv.order_id
        GROUP BY r.restaurant_id, r.name
        ORDER BY average_rating IS NULL, average_rating DESC, r.name;
    """
    rows = conn.execute(query).fetchall()

    if not rows:
        print("There are no restaurants.")
        return

    print("Average review rating per restaurant:")
    for name, average_rating in rows:
        rating = f"{average_rating:.1f}" if average_rating is not None else "No reviews"
        print(f"  {name:<30} {rating}")


def delete_customer_account(conn):
    """Delete a customer who has asked for their account to be removed.

    Asks for a customer ID and confirms before deleting. Try it on a customer
    with orders: what does the database do, and why? The function should
    explain the problem to the user rather than crash.
    """
    customer_id = ask_int("Please enter the customer ID: ")
    customer = conn.execute(
        "SELECT name FROM customers WHERE customer_id = ?;",
        (customer_id,),
    ).fetchone()

    if customer is None:
        print(f"No customer has ID {customer_id}; nothing was deleted.")
        return

    confirmation = input(
        f"Delete the account for {customer[0]}? (y/n): "
    ).strip().lower()
    if confirmation not in {"y", "yes"}:
        print("Deletion cancelled; nothing was changed.")
        return

    try:
        conn.execute(
            "DELETE FROM customers WHERE customer_id = ?;",
            (customer_id,),
        )
        conn.commit()
    except sqlite3.IntegrityError as error:
        conn.rollback()
        print(
            "The account could not be deleted because related records still "
            f"refer to this customer: {error}"
        )
        return

    print(f"Deleted the account for {customer[0]}.")


MENU = [
    ("Find a customer by email", find_customer),
    ("Customer order history", customer_order_history),
    ("Bad reviews to follow up", bad_reviews),
    ("Average rating per restaurant", average_rating_per_restaurant),
    ("Delete a customer account", delete_customer_account),
]
