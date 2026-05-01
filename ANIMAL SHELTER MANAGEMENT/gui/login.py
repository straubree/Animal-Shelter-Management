from tkinter import *
from tkinter import messagebox
from database import get_connection
from gui.dashboard import Dashboard
from gui.styles import *

# global session (simple approach)
CURRENT_STAFF_ID = None


class LoginPage:
    def __init__(self, root):
        self.root = root
        self.root.title("Login - Animal Shelter System")
        self.root.geometry("400x300")
        self.root.configure(bg=BG_MAIN)
        self.root.resizable(True, True)

        Label(
            root,
            text="🐾 STAFF LOGIN",
            font=TITLE_FONT,
            bg=BG_MAIN,
            fg=TEXT_MAIN
        ).pack(pady=20)

        form = Frame(root, bg=BG_MAIN)
        form.pack(pady=10)

        Label(form, text="Username", bg=BG_MAIN,
              fg=TEXT_MAIN, font=TEXT_FONT).grid(row=0, column=0, pady=5)

        self.username = Entry(form, width=25)
        self.username.grid(row=0, column=1, pady=5)

        Label(form, text="Password", bg=BG_MAIN,
              fg=TEXT_MAIN, font=TEXT_FONT).grid(row=1, column=0, pady=5)

        self.password = Entry(form, width=25, show="*")
        self.password.grid(row=1, column=1, pady=5)

        Button(
            root,
            text="🔐 Login",
            bg=BTN_BG,
            fg="white",
            font=BTN_FONT,
            width=15,
            command=self.login
        ).pack(pady=20)

    def login(self):
        global CURRENT_STAFF_ID

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT staff_id
            FROM staff
            WHERE username=%s AND password=%s
        """, (self.username.get(), self.password.get()))

        row = cur.fetchone()
        conn.close()

        if row:
            CURRENT_STAFF_ID = row[0]

            # clear window
            for w in self.root.winfo_children():
                w.destroy()

            # open dashboard
            Dashboard(self.root)
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")
