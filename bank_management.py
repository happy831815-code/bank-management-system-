import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# ------------------ DATABASE SETUP ------------------
conn = sqlite3.connect("bank_system.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts (
    acc_no INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    balance REAL DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    acc_no INTEGER,
    type TEXT,
    amount REAL,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (acc_no) REFERENCES accounts(acc_no)
)
""")

conn.commit()

# ------------------ FUNCTIONS ------------------
def create_account():
    acc_no = entry_acc_no_create.get().strip()
    name = entry_name.get().strip()
    deposit = entry_deposit.get().strip()

    if acc_no == "" or name == "" or deposit == "":
        messagebox.showerror("Error", "All fields are required!")
        return

    try:
        acc_no = int(acc_no)
        deposit = float(deposit)
        if deposit < 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Enter valid numeric values!")
        return

    # check duplicate acc no
    cursor.execute("SELECT * FROM accounts WHERE acc_no=?", (acc_no,))
    if cursor.fetchone():
        messagebox.showerror("Error", "Account number already exists!")
        return

    cursor.execute("INSERT INTO accounts (acc_no, name, balance) VALUES (?, ?, ?)", (acc_no, name, deposit))
    conn.commit()
    cursor.execute("INSERT INTO transactions (acc_no, type, amount) VALUES (?, ?, ?)",
                   (acc_no, "Deposit", deposit))
    conn.commit()

    messagebox.showinfo("Success", f"Account created successfully!\nAccount No: {acc_no}")
    entry_acc_no_create.delete(0, tk.END)
    entry_name.delete(0, tk.END)
    entry_deposit.delete(0, tk.END)
    show_accounts()

def deposit_money():
    acc_no = entry_acc_no.get().strip()
    amount = entry_amount.get().strip()

    if acc_no == "" or amount == "":
        messagebox.showerror("Error", "All fields are required!")
        return

    try:
        acc_no = int(acc_no)
        amount = float(amount)
    except ValueError:
        messagebox.showerror("Error", "Enter valid details!")
        return

    cursor.execute("SELECT balance FROM accounts WHERE acc_no=?", (acc_no,))
    data = cursor.fetchone()
    if not data:
        messagebox.showerror("Error", "Account not found!")
        return

    new_balance = data[0] + amount
    cursor.execute("UPDATE accounts SET balance=? WHERE acc_no=?", (new_balance, acc_no))
    cursor.execute("INSERT INTO transactions (acc_no, type, amount) VALUES (?, ?, ?)",
                   (acc_no, "Deposit", amount))
    conn.commit()
    messagebox.showinfo("Success", "Amount deposited successfully!")
    entry_acc_no.delete(0, tk.END)
    entry_amount.delete(0, tk.END)
    show_accounts()

def withdraw_money():
    acc_no = entry_acc_no.get().strip()
    amount = entry_amount.get().strip()

    if acc_no == "" or amount == "":
        messagebox.showerror("Error", "All fields are required!")
        return

    try:
        acc_no = int(acc_no)
        amount = float(amount)
    except ValueError:
        messagebox.showerror("Error", "Enter valid details!")
        return

    cursor.execute("SELECT balance FROM accounts WHERE acc_no=?", (acc_no,))
    data = cursor.fetchone()
    if not data:
        messagebox.showerror("Error", "Account not found!")
        return

    if data[0] < amount:
        messagebox.showerror("Error", "Insufficient balance!")
        return

    new_balance = data[0] - amount
    cursor.execute("UPDATE accounts SET balance=? WHERE acc_no=?", (new_balance, acc_no))
    cursor.execute("INSERT INTO transactions (acc_no, type, amount) VALUES (?, ?, ?)",
                   (acc_no, "Withdraw", amount))
    conn.commit()
    messagebox.showinfo("Success", "Amount withdrawn successfully!")
    entry_acc_no.delete(0, tk.END)
    entry_amount.delete(0, tk.END)
    show_accounts()

def show_accounts():
    for row in tree_accounts.get_children():
        tree_accounts.delete(row)
    cursor.execute("SELECT * FROM accounts")
    for acc in cursor.fetchall():
        tree_accounts.insert("", tk.END, values=acc)

def show_transactions():
    for row in tree_trans.get_children():
        tree_trans.delete(row)
    cursor.execute("""
        SELECT t.id, t.acc_no, a.name, t.type, t.amount, t.date
        FROM transactions t
        JOIN accounts a ON a.acc_no = t.acc_no
        ORDER BY t.date DESC
    """)
    for tr in cursor.fetchall():
        tree_trans.insert("", tk.END, values=tr)

# ------------------ MAIN WINDOW ------------------
root = tk.Tk()
root.title("🏦 Bank Management System")
root.geometry("850x600")
root.config(bg="#EAF2F8")

style = ttk.Style()
style.theme_use("clam")
style.configure("TNotebook.Tab", font=("Poppins", 11, "bold"), padding=[10, 5])
style.configure("Treeview.Heading", font=("Poppins", 10, "bold"), background="#BFBA30")
style.configure("TButton", font=("Poppins", 10, "bold"), padding=6, relief="flat", background="#CC600D")

notebook = ttk.Notebook(root)
notebook.pack(pady=10, expand=True, fill="both")

# ------------------ TAB 1: Create Account ------------------
tab1 = tk.Frame(notebook, bg="#EBF5FB")
notebook.add(tab1, text="➕ Create Account")

tk.Label(tab1, text="Account Number:", font=("Poppins", 11), bg="#EBF5FB").pack(pady=8)
entry_acc_no_create = tk.Entry(tab1, font=("Poppins", 11))
entry_acc_no_create.pack()

tk.Label(tab1, text="Full Name:", font=("Poppins", 11), bg="#EBF5FB").pack(pady=8)
entry_name = tk.Entry(tab1, font=("Poppins", 11))
entry_name.pack()

tk.Label(tab1, text="Initial Deposit (₹):", font=("Poppins", 11), bg="#EBF5FB").pack(pady=8)
entry_deposit = tk.Entry(tab1, font=("Poppins", 11))
entry_deposit.pack()

tk.Button(tab1, text="Create Account", command=create_account, bg="#C31B99", fg="white",
          font=("Poppins", 11, "bold")).pack(pady=15)

tree_accounts = ttk.Treeview(tab1, columns=("Acc No", "Name", "Balance"), show="headings", height=10)
tree_accounts.heading("Acc No", text="Account No")
tree_accounts.heading("Name", text="Name")
tree_accounts.heading("Balance", text="Balance (₹)")
tree_accounts.pack(padx=10, pady=10, fill="both", expand=True)

# ------------------ TAB 2: Deposit / Withdraw ------------------
tab2 = tk.Frame(notebook, bg="#EBF5FB")
notebook.add(tab2, text="💰 Deposit / Withdraw")

tk.Label(tab2, text="Account No:", font=("Poppins", 11), bg="#EBF5FB").pack(pady=10)
entry_acc_no = tk.Entry(tab2, font=("Poppins", 11))
entry_acc_no.pack()

tk.Label(tab2, text="Amount (₹):", font=("Poppins", 11), bg="#EBF5FB").pack(pady=10)
entry_amount = tk.Entry(tab2, font=("Poppins", 11))
entry_amount.pack()

frame_btn = tk.Frame(tab2, bg="#EBF5FB")
frame_btn.pack(pady=20)

tk.Button(frame_btn, text="Deposit", command=deposit_money, bg="#27AE60", fg="white",
          font=("Poppins", 11, "bold"), width=12).grid(row=0, column=0, padx=10)
tk.Button(frame_btn, text="Withdraw", command=withdraw_money, bg="#E74C3C", fg="white",
          font=("Poppins", 11, "bold"), width=12).grid(row=0, column=1, padx=10)

# ------------------ TAB 3: Transactions ------------------
tab3 = tk.Frame(notebook, bg="#EBF5FB")
notebook.add(tab3, text="📜 Transactions")

tk.Button(tab3, text="🔄 Refresh", command=show_transactions, bg="#5DADE2", fg="white",
          font=("Poppins", 11, "bold")).pack(pady=10)

tree_trans = ttk.Treeview(tab3, columns=("ID", "Acc No", "Name", "Type", "Amount", "Date"),
                          show="headings", height=15)
for col in ("ID", "Acc No", "Name", "Type", "Amount", "Date"):
    tree_trans.heading(col, text=col)
tree_trans.pack(padx=10, pady=10, fill="both", expand=True)

# Load initial data
show_accounts()
show_transactions()

root.mainloop()
