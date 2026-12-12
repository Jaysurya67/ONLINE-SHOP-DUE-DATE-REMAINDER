
from datetime import date, datetime

DATA_FILE = "shop.txt"
FIELDS = ["order_id", "customer", "product", "expected_date", "status"]
DATE_FORMAT = "%Y-%m-%d"


class ReminderError(Exception):
    """Raised for any invalid input; the message tells the user what is wrong."""


def load_orders(filename=DATA_FILE):
    """Read all orders. Bad lines are skipped, never crash."""
    orders = []
    try:
        with open(filename, "r") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split(",")
                if len(parts) != len(FIELDS):
                    continue
                rec = dict(zip(FIELDS, parts))
                try:
                    rec["expected_date"] = datetime.strptime(
                        rec["expected_date"], DATE_FORMAT).date()
                except ValueError:
                    continue                      # skip a line with a damaged date
                orders.append(rec)
    except FileNotFoundError:
        pass                                      # first run: file not created yet
    except OSError as e:
        print(f"Could not read the data file: {e}")
    return orders


def save_orders(orders, filename=DATA_FILE):
    """Rewrite the whole file from the list."""
    try:
        with open(filename, "w") as f:
            for o in orders:
                row = [o["order_id"], o["customer"], o["product"],
                       o["expected_date"].strftime(DATE_FORMAT), o["status"]]
                f.write(",".join(row) + "\n")
        return True
    except OSError as e:
        print(f"Could not save the data file: {e}")
        return False

def parse_date(text):
    text = text.strip()
    try:
        return datetime.strptime(text, DATE_FORMAT).date()
    except ValueError:
        raise ReminderError("Invalid date. Use YYYY-MM-DD, e.g. 2026-12-12 "
                            "(and make sure the date really exists).")


def clean_text(value, label):
    value = " ".join(value.split())
    if value == "":
        raise ReminderError(f"{label} cannot be empty.")
    if "," in value:
        raise ReminderError(f"{label} cannot contain a comma.")
    if len(value) > 40:
        raise ReminderError(f"{label} cannot be longer than 40 characters.")
    return value


def parse_days(text):
    try:
        n = int(text.strip())
    except ValueError:
        raise ReminderError("Number of days must be a whole number, e.g. 3.")
    if n < 0 or n > 365:
        raise ReminderError("Number of days must be between 0 and 365.")
    return n


def days_left(order, today):
    """Today counts as day 0. Negative means overdue."""
    return (order["expected_date"] - today).days


def next_order_id(orders):
    if not orders:
        return "ORD101"
    return f"ORD{max(int(o['order_id'][3:]) for o in orders) + 1}"


def add_order(orders, customer, product, date_text):
    """Feature 1: store a new delivery date. Returns the new record."""
    rec = {
        "order_id": next_order_id(orders),
        "customer": clean_text(customer, "Customer name"),
        "product": clean_text(product, "Product name"),
        "expected_date": parse_date(date_text),
        "status": "Pending",
    }
    orders.append(rec)
    return rec


def pending(orders):
    return [o for o in orders if o["status"] == "Pending"]


def overdue_orders(orders, today):
    """Feature 3: pending orders whose date has passed, most overdue first."""
    late = [o for o in pending(orders) if days_left(o, today) < 0]
    return sorted(late, key=lambda o: o["expected_date"])


def due_within(orders, today, n):
    """Feature 2: pending orders due from today (day 0) up to day N."""
    return sorted((o for o in pending(orders) if 0 <= days_left(o, today) <= n),
                  key=lambda o: o["expected_date"])


def reminder_list(orders, today, n):
    """Rule: overdue items are shown first, then the ones due within N days."""
    return overdue_orders(orders, today) + due_within(orders, today, n)


def sorted_by_nearest(orders):
    """Feature 4: all pending orders, nearest date first."""
    return sorted(pending(orders), key=lambda o: o["expected_date"])


def mark_delivered(orders, order_id):
    order_id = order_id.strip().upper()
    for o in orders:
        if o["order_id"] == order_id:
            if o["status"] == "Delivered":
                raise ReminderError(f"{order_id} is already marked as Delivered.")
            o["status"] = "Delivered"
            return o
    raise ReminderError(f"Order {order_id} was not found.")


def status_text(order, today):
    d = days_left(order, today)
    if d < 0:
        return f"OVERDUE by {-d} day(s)"
    if d == 0:
        return "DUE TODAY (day 0)"
    return f"Due in {d} day(s)"
