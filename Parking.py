import json
import os
import math
from datetime import datetime

DATA_FILE = "parking_data.json"

class FlatRatePricing:
    def calculate_fee(self, minutes):
        return 15.00

    def description(self):
        return "Flat Rate: R15.00 per visit"


class HourlyPricing:
    def calculate_fee(self, minutes):
        hours = math.ceil(minutes / 60)
        return hours * 10.00

    def description(self):
        return "Hourly Rate: R10.00 per hour or part thereof"


class CappedHourlyPricing:
    def calculate_fee(self, minutes):
        hours = math.ceil(minutes / 60)
        return min(hours * 12.00, 60.00)

    def description(self):
        return "Hourly Rate: R12.00 per hour, capped at R60.00 per day"


MALLS = {
    "1": {
        "name": "Gateway Theatre of Shopping",
        "location": "Umhlanga, Durban",
        "capacity": 250,
        "pricing": FlatRatePricing()
    },
    "2": {
        "name": "Pavilion Shopping Centre",
        "location": "Westville, Durban",
        "capacity": 180,
        "pricing": HourlyPricing()
    },
    "3": {
        "name": "La Lucia Mall",
        "location": "La Lucia, Durban",
        "capacity": 150,
        "pricing": CappedHourlyPricing()
    }
}

def load_data():
    if not os.path.exists(DATA_FILE):
        return {
            "users": [],
            "parking_records": [],
            "payments": []
        }

    with open(DATA_FILE, "r") as file:
        return json.load(file)


def save_data(data):
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)


def input_number(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a number.")


def pause():
    input("\nPress Enter to continue...")


def find_user(data, username):
    for user in data["users"]:
        if user["username"] == username:
            return user
    return None


def select_mall():
    print("\nAvailable Malls:")
    for key, mall in MALLS.items():
        print(f"{key}. {mall['name']} - {mall['location']}")

    while True:
        choice = input("Select mall number: ")

        if choice in MALLS:
            return choice

        print("Invalid mall selection. Try again.")


def count_currently_parked(data, mall_id):
    count = 0

    for record in data["parking_records"]:
        if record["mall_id"] == mall_id and record["exit_time"] is None:
            count += 1

    return count


def get_active_parking_record(data, username):
    for record in data["parking_records"]:
        if record["username"] == username and record["exit_time"] is None:
            return record

    return None

def register(data):
    print("\n--- Register Account ---")

    username = input("Create username: ").strip()

    if find_user(data, username):
        print("Username already exists.")
        return

    password = input("Create password: ").strip()

    print("\nChoose role:")
    print("1. Customer")
    print("2. Parking Administrator")
    print("3. Owner/Shareholder")

    role_choice = input("Enter role number: ")

    if role_choice == "1":
        role = "customer"
        mall_id = None
    elif role_choice == "2":
        role = "admin"
        mall_id = select_mall()
    elif role_choice == "3":
        role = "owner"
        mall_id = None
    else:
        print("Invalid role.")
        return

    user = {
        "username": username,
        "password": password,
        "role": role,
        "mall_id": mall_id
    }

    data["users"].append(user)
    save_data(data)

    print("Account created successfully.")


def login(data):
    print("\n--- Login ---")

    username = input("Username: ").strip()
    password = input("Password: ").strip()

    user = find_user(data, username)

    if user and user["password"] == password:
        print(f"Login successful. Welcome, {username}.")
        return user

    print("Invalid username or password.")
    return None


def register_vehicle_entry(data, user):
    print("\n--- Vehicle Entry ---")

    active = get_active_parking_record(data, user["username"])

    if active:
        print("You already have a vehicle currently parked.")
        return

    mall_id = select_mall()
    mall = MALLS[mall_id]

    current_count = count_currently_parked(data, mall_id)

    if current_count >= mall["capacity"]:
        print("Sorry, this mall parking is currently full.")
        return

    plate = input("Enter vehicle registration number: ").strip().upper()

    record = {
        "username": user["username"],
        "vehicle_plate": plate,
        "mall_id": mall_id,
        "entry_time": datetime.now().isoformat(),
        "exit_time": None,
        "duration_minutes": None,
        "fee": None,
        "paid": False
    }

    data["parking_records"].append(record)
    save_data(data)

    print(f"Vehicle entry recorded at {mall['name']}.")


def register_vehicle_exit(data, user):
    print("\n--- Vehicle Exit ---")

    record = get_active_parking_record(data, user["username"])

    if not record:
        print("You do not have an active parked vehicle.")
        return

    mall = MALLS[record["mall_id"]]

    entry_time = datetime.fromisoformat(record["entry_time"])
    exit_time = datetime.now()

    duration = exit_time - entry_time
    duration_minutes = max(1, math.ceil(duration.total_seconds() / 60))

    fee = mall["pricing"].calculate_fee(duration_minutes)

    print(f"\nMall: {mall['name']}")
    print(f"Pricing Applied: {mall['pricing'].description()}")
    print(f"Duration: {duration_minutes} minutes")
    print(f"Amount payable: R{fee:.2f}")

    confirm = input("Do you want to pay now? yes/no: ").lower()

    if confirm == "yes":
        record["exit_time"] = exit_time.isoformat()
        record["duration_minutes"] = duration_minutes
        record["fee"] = fee
        record["paid"] = True

        payment = {
            "username": user["username"],
            "mall_id": record["mall_id"],
            "vehicle_plate": record["vehicle_plate"],
            "amount": fee,
            "payment_time": datetime.now().isoformat()
        }

        data["payments"].append(payment)
        save_data(data)

        print("Payment successful. You may exit.")
    else:
        print("Payment cancelled. Vehicle remains active.")


def view_customer_history(data, user):
    print("\n--- Parking History ---")

    found = False

    for record in data["parking_records"]:
        if record["username"] == user["username"]:
            found = True
            mall = MALLS[record["mall_id"]]

            print("\n-------------------------")
            print(f"Mall: {mall['name']}")
            print(f"Vehicle: {record['vehicle_plate']}")
            print(f"Entry: {record['entry_time']}")
            print(f"Exit: {record['exit_time']}")
            print(f"Fee: R{record['fee'] if record['fee'] else 0}")
            print(f"Paid: {record['paid']}")

    if not found:
        print("No parking history found.")


def customer_menu(data, user):
    while True:
        print("\n=== Customer Menu ===")
        print("1. Register Vehicle Entry")
        print("2. Register Vehicle Exit and Pay")
        print("3. View Parking History")
        print("4. Check Current Parking Status")
        print("5. Logout")

        choice = input("Choose option: ")

        if choice == "1":
            register_vehicle_entry(data, user)
        elif choice == "2":
            register_vehicle_exit(data, user)
        elif choice == "3":
            view_customer_history(data, user)
        elif choice == "4":
            active = get_active_parking_record(data, user["username"])
            if active:
                mall = MALLS[active["mall_id"]]
                print(f"You are currently parked at {mall['name']}.")
            else:
                print("You are not currently parked.")
        elif choice == "5":
            break
        else:
            print("Invalid choice.")

        pause()

def admin_menu(data, user):
    mall_id = user["mall_id"]
    mall = MALLS[mall_id]

    while True:
        print(f"\n=== Parking Administrator Menu: {mall['name']} ===")
        print("1. View Currently Parked Vehicles")
        print("2. Monitor Parking Capacity")
        print("3. View Daily Parking Activity")
        print("4. Logout")

        choice = input("Choose option: ")

        if choice == "1":
            print("\nCurrently Parked Vehicles:")
            found = False

            for record in data["parking_records"]:
                if record["mall_id"] == mall_id and record["exit_time"] is None:
                    found = True
                    print(f"{record['vehicle_plate']} - Customer: {record['username']}")

            if not found:
                print("No vehicles currently parked.")

        elif choice == "2":
            current = count_currently_parked(data, mall_id)
            print(f"Capacity: {current}/{mall['capacity']} vehicles")

        elif choice == "3":
            total = 0

            for record in data["parking_records"]:
                if record["mall_id"] == mall_id:
                    total += 1

            print(f"Total parking activity for {mall['name']}: {total} records")

        elif choice == "4":
            break

        else:
            print("Invalid choice.")

        pause()

def generate_mall_report(data, mall_id):
    mall = MALLS[mall_id]

    records = [
        r for r in data["parking_records"]
        if r["mall_id"] == mall_id and r["paid"]
    ]

    total_vehicles = len(records)
    total_revenue = sum(r["fee"] for r in records if r["fee"] is not None)

    durations = [
        r["duration_minutes"] for r in records
        if r["duration_minutes"] is not None
    ]

    average_duration = sum(durations) / len(durations) if durations else 0

    print("\n----------------------------")
    print(f"Mall: {mall['name']}")
    print(f"Pricing: {mall['pricing'].description()}")
    print(f"Total Vehicles Parked: {total_vehicles}")
    print(f"Total Revenue: R{total_revenue:.2f}")
    print(f"Average Duration: {average_duration:.2f} minutes")


def owner_menu(data):
    while True:
        print("\n=== Owner/Shareholder Menu ===")
        print("1. View Report for One Mall")
        print("2. View Cross-Mall Comparison")
        print("3. Logout")

        choice = input("Choose option: ")

        if choice == "1":
            mall_id = select_mall()
            generate_mall_report(data, mall_id)

        elif choice == "2":
            print("\n=== Cross-Mall Comparison Report ===")
            for mall_id in MALLS:
                generate_mall_report(data, mall_id)

        elif choice == "3":
            break

        else:
            print("Invalid choice.")

        pause()

def main():
    data = load_data()

    while True:
        print("\n==============================")
        print("Parking Management System")
        print("==============================")
        print("1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Choose option: ")

        if choice == "1":
            register(data)

        elif choice == "2":
            user = login(data)

            if user:
                if user["role"] == "customer":
                    customer_menu(data, user)
                elif user["role"] == "admin":
                    admin_menu(data, user)
                elif user["role"] == "owner":
                    owner_menu(data)

        elif choice == "3":
            print("Thank you for using the Parking Management System.")
            break

        else:
            print("Invalid choice. Please select 1, 2, or 3.")

        pause()
main()
