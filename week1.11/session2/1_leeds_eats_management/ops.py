"""Operations: keeping orders moving between restaurants, drivers and customers.

Main tables: orders, restaurants, drivers, menu_items.
"""

import math
import sqlite3

from db import ask_int


def restaurants_with_no_orders(conn):
    """List every restaurant that has never received an order.

    Shows each restaurant's ID and name, sorted by name. If there are none,
    says so instead of printing an empty list.

    FINISHED: use this as a model for the others.
    """
    query = """
        SELECT r.restaurant_id, r.name
        FROM restaurants r
        LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
        WHERE o.order_id IS NULL
        ORDER BY r.name;
    """
    rows = conn.execute(query).fetchall()

    if not rows:
        print("Every restaurant has had at least one order.")
        return

    print(f"{len(rows)} restaurant(s) with no orders:")
    for restaurant_id, name in rows:
        print(f"  {restaurant_id:>4}  {name}")


def busiest_restaurants(conn):
    """Show the 5 restaurants with the most orders.

    Shows each restaurant's name and number of orders, busiest first.
    """
    query = """
        SELECT r.name, COUNT(o.order_id) AS order_count
        FROM restaurants r
        LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
        GROUP BY r.restaurant_id, r.name
        ORDER BY order_count DESC, r.name
        LIMIT 5;
    """
    rows = conn.execute(query).fetchall()

    if not rows:
        print("No restaurants found.")
        return

    print("5 busiest restaurants:")
    for name, order_count in rows:
        print(f"  {name:<25} {order_count:>4} order(s)")


def orders_waiting_for_a_driver(conn):
    """List the orders that don't have a driver yet.

    Shows the order ID, the restaurant's name and the order time, oldest
    first, so the longest-waiting orders are at the top.
    """
    query = """
        SELECT o.order_id, r.name, o.order_time
        FROM orders o
        JOIN restaurants r ON o.restaurant_id = r.restaurant_id
        WHERE o.driver_id IS NULL
        ORDER BY o.order_time, o.order_id;
    """
    rows = conn.execute(query).fetchall()

    if not rows:
        print("There are no orders waiting for a driver.")
        return

    print(f"{len(rows)} order(s) waiting for a driver:")
    for order_id, restaurant, order_time in rows:
        print(f"  #{order_id:<6} {restaurant:<25} {order_time}")


def assign_driver(conn):
    """Assign a driver to an order.

    Asks for an order ID and a driver ID, updates the order and saves the
    change. Confirms it worked. If the order or driver doesn't exist, tells
    the user instead of crashing.
    """
    order_id = ask_int("Please enter the order ID: ")
    driver_id = ask_int("Please enter the driver ID: ")

    if conn.execute(
        "SELECT 1 FROM orders WHERE order_id = ?;",
        (order_id,),
    ).fetchone() is None:
        print(f"No order has ID {order_id}; nothing was changed.")
        return

    if conn.execute(
        "SELECT 1 FROM drivers WHERE driver_id = ?;",
        (driver_id,),
    ).fetchone() is None:
        print(f"No driver has ID {driver_id}; nothing was changed.")
        return

    try:
        conn.execute(
            "UPDATE orders SET driver_id = ? WHERE order_id = ?;",
            (driver_id, order_id),
        )
        conn.commit()
        print(f"Assigned driver {driver_id} to order {order_id}.")
    except sqlite3.IntegrityError as error:
        conn.rollback()
        print(f"The assignment was rejected: {error}")


def mark_delivered(conn):
    """Set an order's status to delivered.

    Asks for an order ID, updates it and saves the change. If no order has
    that ID, tells the user nothing was changed.
    """
    order_id = ask_int("Please enter the order ID: ")
    cursor = conn.execute(
        "UPDATE orders SET status = 'delivered' WHERE order_id = ?;",
        (order_id,),
    )

    if cursor.rowcount == 0:
        conn.rollback()
        print(f"No order has ID {order_id}; nothing was changed.")
        return

    conn.commit()
    print(f"Order {order_id} is marked as delivered.")


def add_menu_item(conn):
    """Add a new dish to a restaurant's menu.

    Asks for the restaurant ID, the dish name, the price and whether it's
    vegetarian. Adds the dish, saves it and shows its new item ID. If the
    restaurant doesn't exist or the price isn't above 0, tells the user.
    """
    restaurant_id = ask_int("Please enter the restaurant ID: ")
    if conn.execute(
        "SELECT 1 FROM restaurants WHERE restaurant_id = ?;",
        (restaurant_id,),
    ).fetchone() is None:
        print(f"No restaurant has ID {restaurant_id}; the menu item was not added.")
        return

    name = input("Please enter the dish name: ").strip()
    if not name:
        print("The dish name cannot be empty.")
        return

    try:
        price = float(input("Please enter the price: ").strip())
    except ValueError:
        print("Please enter a valid price.")
        return
    if not math.isfinite(price) or price <= 0:
        print("The price must be a finite number above 0.")
        return

    while True:
        vegetarian_answer = input("Is it vegetarian? (y/n): ").strip().lower()
        if vegetarian_answer in {"y", "yes", "n", "no"}:
            is_vegetarian = int(vegetarian_answer in {"y", "yes"})
            break
        print("Please answer y or n.")

    try:
        cursor = conn.execute(
            """
            INSERT INTO menu_items (restaurant_id, name, price, is_vegetarian)
            VALUES (?, ?, ?, ?);
            """,
            (restaurant_id, name, price, is_vegetarian),
        )
        conn.commit()
    except sqlite3.IntegrityError as error:
        conn.rollback()
        print(f"The menu item could not be added: {error}")
        return

    print(f"Added menu item {cursor.lastrowid}: {name}.")


MENU = [
    ("Restaurants with no orders", restaurants_with_no_orders),
    ("Busiest restaurants", busiest_restaurants),
    ("Orders waiting for a driver", orders_waiting_for_a_driver),
    ("Assign a driver to an order", assign_driver),
    ("Mark an order as delivered", mark_delivered),
    ("Add a menu item", add_menu_item),
]
