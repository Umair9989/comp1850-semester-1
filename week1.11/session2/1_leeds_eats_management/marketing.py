"""Marketing: Eat Points, rewards and promotions.

Main tables: loyalty_accounts, rewards, reward_transactions, customers,
orders, restaurants.
"""

import sqlite3

from db import ask_int


def customers_without_eat_points(conn):
    """List customers who haven't opened an Eat Points account.

    Shows each customer's name and email, so marketing can invite them.
    """
    rows = conn.execute(
        """
        SELECT c.name, c.email
        FROM customers c
        LEFT JOIN loyalty_accounts la ON c.customer_id = la.customer_id
        WHERE la.account_id IS NULL
        ORDER BY c.name;
        """
    ).fetchall()

    if not rows:
        print("Every customer has an Eat Points account.")
        return

    print(f"{len(rows)} customer(s) without Eat Points:")
    for name, email in rows:
        print(f"  {name:<25} {email}")


def reward_usage(conn):
    """Show how many times each reward has been used.

    Shows each reward's name and number of uses, most popular first.
    Rewards nobody has used still appear, showing 0.
    """
    query = """
        SELECT rw.name, COUNT(rt.reward_id) AS uses
        FROM rewards rw
        LEFT JOIN reward_transactions rt ON rw.reward_id = rt.reward_id
        GROUP BY rw.reward_id, rw.name
        ORDER BY uses DESC, rw.name;
    """
    rows = conn.execute(query).fetchall()

    if not rows:
        print("There are no rewards.")
        return

    print("Reward usage (most popular first):")
    for name, uses in rows:
        print(f"  {name:<35} {uses:>4} use(s)")


def top_referrers(conn):
    """Show the 5 customers who have referred the most new customers.

    Shows each referrer's name and how many people they referred, highest
    first.
    """
    query = """
        SELECT referrer.name, COUNT(referred.customer_id) AS referrals
        FROM customers referrer
        JOIN customers referred ON referred.referred_by = referrer.customer_id
        GROUP BY referrer.customer_id, referrer.name
        ORDER BY referrals DESC, referrer.name
        LIMIT 5;
    """
    rows = conn.execute(query).fetchall()

    if not rows:
        print("There are no recorded referrals.")
        return

    print("Top referrers:")
    for name, referrals in rows:
        print(f"  {name:<25} {referrals:>4} referral(s)")


def add_reward(conn):
    """Add a new Eat Points reward.

    Asks for the reward's name, its points cost and the tier it needs
    (bronze, silver or gold). Adds it and saves the change. If the tier isn't
    one of the three, tells the user instead of crashing.
    """
    name = input("Please enter the reward name: ").strip()
    if not name:
        print("The reward name cannot be empty.")
        return

    points_cost = ask_int("Please enter the points cost: ")
    if points_cost <= 0:
        print("The points cost must be greater than 0.")
        return

    tier = input("Required tier (bronze, silver or gold): ").strip().lower()
    if tier not in {"bronze", "silver", "gold"}:
        print("Tier must be bronze, silver or gold; the reward was not added.")
        return

    try:
        cursor = conn.execute(
            """
            INSERT INTO rewards (name, points_cost, tier_required)
            VALUES (?, ?, ?);
            """,
            (name, points_cost, tier),
        )
        conn.commit()
    except sqlite3.IntegrityError as error:
        conn.rollback()
        print(f"The reward could not be added: {error}")
        return

    print(f"Added reward {name} with ID {cursor.lastrowid}.")


def orders_by_cuisine_chart(conn):
    """Draw a bar chart of the number of orders for each cuisine.

    One bar per cuisine, with a title and labelled axes. See section 8 of
    example.py.
    """
    query = """
        SELECT r.cuisine, COUNT(o.order_id) AS order_count
        FROM restaurants r
        LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
        GROUP BY r.cuisine
        ORDER BY order_count DESC, r.cuisine;
    """
    rows = conn.execute(query).fetchall()
    if not rows:
        print("There is no cuisine data to chart.")
        return

    import matplotlib.pyplot as plt

    cuisines = [cuisine or "Unknown" for cuisine, _ in rows]
    order_counts = [order_count for _, order_count in rows]

    plt.figure(figsize=(9, 5))
    plt.barh(cuisines, order_counts)
    plt.gca().invert_yaxis()
    plt.xlabel("Orders")
    plt.ylabel("Cuisine")
    plt.title("Orders by cuisine")
    plt.tight_layout()
    plt.show()


MENU = [
    ("Customers without Eat Points", customers_without_eat_points),
    ("Reward usage", reward_usage),
    ("Top referrers", top_referrers),
    ("Add a new reward", add_reward),
    ("Chart: orders by cuisine", orders_by_cuisine_chart),
]
