"""HR: looking after Leeds Eats' drivers.

Main tables: drivers, orders.
"""
import sqlite3

from db import ask_int


def list_drivers(conn):
    """List every driver.

    Shows each driver's ID, name, vehicle and phone number, sorted by name.
    """
    rows = conn.execute(
        "SELECT driver_id, name, vehicle, phone FROM drivers ORDER BY name;"
    ).fetchall()

    if not rows:
        print("There are no drivers.")
        return

    print(f"{len(rows)} driver(s):")
    for driver_id, name, vehicle, phone in rows:
        print(f"  {driver_id:>4}  {name:<25} {vehicle or '':<12} {phone or 'No phone on file'}")


def driver_workload(conn):
    """Show how many orders each driver has delivered.

    Every driver appears, including drivers with no deliveries, who show 0.
    Lowest first, so HR can spot who isn't getting work.
    """
    query = """
        SELECT d.driver_id, d.name, COUNT(o.order_id) AS delivered_orders
        FROM drivers d
        LEFT JOIN orders o
          ON d.driver_id = o.driver_id
         AND o.status = 'delivered'
        GROUP BY d.driver_id, d.name
        ORDER BY delivered_orders, d.name;
    """
    rows = conn.execute(query).fetchall()

    if not rows:
        print("There are no drivers.")
        return

    print("Delivered orders per driver (lowest first):")
    for driver_id, name, delivered_orders in rows:
        print(f"  {driver_id:>4}  {name:<25} {delivered_orders:>4} order(s)")


def add_driver(conn):
    """Add a new driver.

    Asks for the driver's name, vehicle and phone number. Adds them, saves
    the change and shows the driver ID they've been given.
    """
    name = input("Please enter the driver's name: ").strip()
    if not name:
        print("The driver's name cannot be empty.")
        return

    vehicle = input("Please enter the vehicle: ").strip()
    if not vehicle:
        print("The vehicle cannot be empty.")
        return

    phone = input("Please enter the phone number (or leave blank): ").strip() or None

    try:
        cursor = conn.execute(
            "INSERT INTO drivers (name, vehicle, phone) VALUES (?, ?, ?);",
            (name, vehicle, phone),
        )
        conn.commit()
    except sqlite3.IntegrityError as error:
        conn.rollback()
        print(f"The driver could not be added: {error}")
        return

    print(f"Added driver {name} with ID {cursor.lastrowid}.")


def update_driver_phone(conn):
    """Change a driver's phone number.

    Asks for a driver ID and the new number, updates it and saves the change.
    If no driver has that ID, tells the user nothing was changed.
    """
    driver_id = ask_int("Please enter the driver ID: ")
    phone = input("Enter the new phone number (or leave blank to clear it): ").strip() or None
    cursor = conn.execute(
        "UPDATE drivers SET phone = ? WHERE driver_id = ?;",
        (phone, driver_id),
    )

    if cursor.rowcount == 0:
        conn.rollback()
        print(f"No driver has ID {driver_id}; nothing was changed.")
        return

    conn.commit()
    print(f"Updated the phone number for driver {driver_id}.")


MENU = [
    ("List all drivers", list_drivers),
    ("Driver workload", driver_workload),
    ("Add a new driver", add_driver),
    ("Update a driver's phone number", update_driver_phone),
]
