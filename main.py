from datetime import date
import reminders as rem


def show(orders, today, title):
    print(f"\n--- {title} ---")
    if not orders:
        print("No orders to show.")
        return
    print(f"{'Order':<8}{'Customer':<18}{'Product':<22}{'Date':<12}Status")
    print("-" * 80)
    for o in orders:
        print(f"{o['order_id']:<8}{o['customer']:<18}{o['product']:<22}"
              f"{o['expected_date']}  {rem.status_text(o, today)}")
    print(f"Total: {len(orders)}")

def add_menu(orders):
    print("\n--- Add Delivery Date ---")
    rec = rem.add_order(orders,
                        input("Customer name         : "),
                        input("Product name          : "),
                        input("Expected date (YYYY-MM-DD): "))
    if rem.save_orders(orders):
        print(f"Saved. Order ID = {rec['order_id']}")


def main():
    today = date.today()
    orders = rem.load_orders()
    while True:
        print(f"\n===== ONLINE SHOP DUE-DATE REMINDER  (Today: {today}) =====")
        print("1. Add a delivery date")
        print("2. Deliveries due within N days (overdue shown first)")
        print("3. Show overdue deliveries")
        print("4. Show all pending, nearest date first")
        print("5. Mark an order as delivered")
        print("6. Change today's date (for demo/testing)")
        print("7. Exit")
        try:
            choice = input("Enter your choice (1-7): ").strip()
            if choice == "1":
                add_menu(orders)
            elif choice == "2":
                n = rem.parse_days(input("Show deliveries due within how many days? "))
                show(rem.reminder_list(orders, today, n), today,
                     f"Reminders: overdue + due within {n} day(s)")
            elif choice == "3":
                show(rem.overdue_orders(orders, today), today, "Overdue Deliveries")
            elif choice == "4":
                show(rem.sorted_by_nearest(orders), today, "Pending, Nearest Date First")
            elif choice == "5":
                o = rem.mark_delivered(orders, input("Enter order ID: "))
                if rem.save_orders(orders):
                    print(f"{o['order_id']} marked as Delivered.")
            elif choice == "6":
                today = rem.parse_date(input("Enter date (YYYY-MM-DD) or today's real date: "))
                print(f"Today is now {today}.")
            elif choice == "7":
                print("Thank you. Goodbye!")
                break
            else:
                print("Invalid choice. Please enter a number from 1 to 7.")
        except rem.ReminderError as e:
            print(f"Error: {e}")
        except (EOFError, KeyboardInterrupt):
            print("\nProgram closed.")
            break


if __name__ == "__main__":
    main()
