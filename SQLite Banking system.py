import sqlite3
import random
from datetime import datetime

# Creating Table
conn = sqlite3.connect("users.db")
cursor = conn.cursor()

cursor.execute("""CREATE TABLE IF NOT EXISTS users( 
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            account_number TEXT NOT NULL UNIQUE,
            balance REAL NOT NULL)

""")

cursor.execute("""CREATE TABLE IF NOT EXISTS transactions(
            id INTEGER PRIMARY KEY,
            account_number TEXT NOT NULL,
            amount REAL NOT NULL,
            type TEXT NOT NULL,
            date TEXT NOT NULL
            )
""")
conn.commit()


# Creating acoounts
def Create_account(cursor, conn):
    while True:
        username = input("Create a username: ").strip()

        if not username:
            print("Username cannot be empty")
            continue

        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )

        result = cursor.fetchone()

        if result is not None:
            print("Username already exists")

        else:
            password = input("Create a password: ")

            while True:
                account_number = random.randint(1000000000, 9999999999)

                cursor.execute(
                    "SELECT * FROM users WHERE account_number = ?",
                    (account_number,)
                )
                account_result = cursor.fetchone()

                if account_result is None:
                    break

            balance = 0

            cursor.execute(
                "INSERT INTO users (username, password, account_number, balance) VALUES (?,?,?,?)",
                (username, password, account_number, balance))

            conn.commit()
            print("Account Created successfully!")
            print(f"Your account number is {account_number}")
            break


# Login
def Login(cursor):
    username = input("Username: ")
    password = input("Password: ")

    cursor.execute(
        "SELECT * FROM users WHERE username = ? AND password = ?",
        (username, password)
    )

    result = cursor.fetchone()

    if result:
        user_id = result[0]
        print("Welcome", username)
        return user_id

    else:
        print("Incorrect Details")


# Check balance
def Check_balance(cursor, user_id):
    cursor.execute("""
        SELECT balance 
        FROM users 
        WHERE id = ?""",
                   (user_id,))

    result = cursor.fetchone()

    if result:
        balance = result[0]
        print(f"Your balance is GH₵{balance:.2f}")

    else:
        print("No user found")


# Deposit
def Deposit(cursor, conn, user_id):
    try:
        amount = float(input("Enter an amount to deposit: "))
    except ValueError:
        print("Please enter a valid amount!")
        return

    cursor.execute("""
            SELECT balance 
            FROM users 
            WHERE id = ?""",
                   (user_id,))

    result = cursor.fetchone()

    if not result:
        print("No user found")

    else:
        balance = result[0]

        if amount <= 0:
            print("Amount must be greater than 0!")

        else:
            balance += amount

            cursor.execute("""
                    UPDATE users 
                    SET balance = ? 
                    WHERE id = ?""",
                           (balance, user_id))

            # STORING TRANSACTIONS
            cursor.execute(
                "SELECT account_number FROM users WHERE id = ?",
                (user_id,))

            account_result = cursor.fetchone()
            account_number = account_result[0]
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute("""
                    INSERT INTO transactions (account_number, type, amount, date)
                    VALUES (?,?,?,?)""",
                           (account_number, "Deposit", amount, date))

            conn.commit()
            print("Deposit Successfull!")
            print(f"Your New balance is GH₵{balance:.2f}")


# Withdraw
def Withdraw(cursor, conn, user_id):
    try:
        amount = float(input("Enter an amount to Withdraw: "))
    except ValueError:
        print("Please enter a valid amount")
        return

    cursor.execute("""
                SELECT balance 
                FROM users 
                WHERE id = ?""",
                   (user_id,))

    result = cursor.fetchone()

    if not result:
        print("No user found")

    else:
        balance = result[0]

        if amount <= 0:
            print("Withdrawal Amount must be greater than 0")

        elif amount > balance:
            print("Insufficient Funds")

        else:
            balance -= amount

            cursor.execute("""
                    UPDATE users
                    SET balance = ?
                    WHERE id = ?""",
                           (balance, user_id))

            cursor.execute(
                "SELECT account_number FROM users WHERE id = ?",
                (user_id,))

            account_result = cursor.fetchone()
            account_number = account_result[0]
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cursor.execute("""
                    INSERT INTO transactions (account_number, type, amount, date)
                    VALUES (?,?,?,?)""",
                           (account_number, "Withdraw", amount, date))

            conn.commit()
            print("Withdrawal Successfull!")
            print(f"Your New balance is GH₵{balance:.2f}")


# Transfer Money
def Transfer(cursor, conn, user_id):
    # OBTAINING RECIPIENTS DETAILS
    try:
        recipient_acc_num = int(input("Enter the Recepient account number: "))
    except ValueError:
        print("Please enter a valid account number")
        return


    cursor.execute("""
            SELECT account_number, id
            FROM users
            WHERE account_number = ?""",
                   (recipient_acc_num,))

    result = cursor.fetchone()

    if not result:
        print("No user found!")

    else:
        recipient_id = result[1]

        if recipient_id == user_id:
            print("You cannot transfer money to yourself")

        else:
            # SENDER FUNCTIONS
            try:
                amount = float(input("Enter the Transfer amount: "))
            except ValueError:
                print("Please enter a valid amount")
                return

            cursor.execute("""
                    SELECT balance 
                    FROM users 
                    WHERE id = ?""",
                           (user_id,))

            sender_result = cursor.fetchone()

            if not sender_result:
                print("No user found")

            else:
                balance = sender_result[0]

                if amount <= 0:
                    print("Amount must be greater than 0")

                elif amount > balance:
                    print("Insufficient funds!")

                else:
                    print("Sender balance:", balance)
                    print("Amount:", amount)
                    balance -= amount

                    cursor.execute("""
                            UPDATE users
                            SET balance = ?
                            WHERE id = ?""",
                                   (balance, user_id))

                    # RECIPIENT FUNCTIONS
                    cursor.execute("""
                            SELECT balance 
                            FROM users
                            WHERE id = ?""",
                                   (recipient_id,))

                    recipient_result = cursor.fetchone()

                    if not recipient_result:
                        print("No user found")

                    else:

                        recipient_balance = recipient_result[0]
                        recipient_balance += amount

                        cursor.execute("""
                                UPDATE users 
                                SET balance = ?
                                WHERE id = ?""",
                                       (recipient_balance, recipient_id))

                        # SENDER TRANSACTION
                        cursor.execute(
                            "SELECT account_number FROM users WHERE id = ?",
                            (user_id,))

                        sender_account = cursor.fetchone()[0]

                        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                        cursor.execute("""
                                INSERT INTO transactions (account_number, type, amount, date)
                                VALUES (?,?,?,?)""",
                                       (sender_account, "Transfer out", amount, date))

                        # RECIPIENT TRANSACTION
                        cursor.execute(
                            "SELECT account_number FROM users WHERE id = ?",
                            (recipient_id,))

                        recipient_account = cursor.fetchone()[0]

                        cursor.execute("""
                                INSERT INTO transactions (account_number, type, amount, date)
                                VALUES (?,?,?,?)""",
                                       (recipient_account, "Transfer In", amount, date))

                        conn.commit()
                        print("Transfer succesfull!")


def Transaction_history(cursor, user_id):
    print("===== Transaction History =====")

    cursor.execute(
        "SELECT account_number FROM users WHERE id = ?",
        (user_id,))

    account_result = cursor.fetchone()
    account_number = account_result[0]

    cursor.execute("""
            SELECT id, type, amount, date
            FROM transactions
            WHERE account_number = ?""",
                   (account_number,))

    transactions = cursor.fetchall()

    if not transactions:
        print("No transactions found!")

    else:
        for transaction in transactions:
            id, type, amount, date = transaction
            print(f"ID: {id} | {type} | GH₵{amount:.2f} | {date}")


# MAIN MENU
def Main(cursor, conn):
    while True:
        print("==== Banking System ====")
        print("1. Create account")
        print("2. Login")
        print("3. Exit")

        try:
            choice = int(input("Choose an option (1-3): "))
        except ValueError:
            print("Please Enter a Valid option")
            continue

        if choice == 1:
            Create_account(cursor, conn)

        elif choice == 2:
            # BANKING MENU
            user_id = Login(cursor)

            if user_id:
                while True:
                    print("==== Banking Menu ====")
                    print("1. Check balance")
                    print("2. Deposit")
                    print("3. Withdraw")
                    print("4. Transfer")
                    print("5. Transaction History")
                    print("6. Logout")

                    try:
                        choice = int(input("Choose an option (1-6): "))
                    except ValueError:
                        print("Please Enter a Valid option")
                        continue

                    if choice == 1:
                        Check_balance(cursor, user_id)

                    elif choice == 2:
                        Deposit(cursor, conn, user_id)

                    elif choice == 3:
                        Withdraw(cursor, conn, user_id)

                    elif choice == 4:
                        Transfer(cursor, conn, user_id)

                    elif choice == 5:
                        Transaction_history(cursor, user_id)

                    elif choice == 6:
                        Logout()
                        break

                    else: 
                        print("Invalid option")

        elif choice == 3:
            break

        else:
            print("Invalid choice")


# Logout
def Logout():
    print("Logged out successfully!")


Main(cursor, conn)
