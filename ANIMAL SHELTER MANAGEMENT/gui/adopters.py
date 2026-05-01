from tkinter import *
from tkinter import ttk, messagebox
from database import get_connection
from gui.styles import *

class AdoptersPage:
    def __init__(self, frame):
        Label(frame, text="👩‍👦 Adopters", bg=BG_MAIN, fg=TEXT_MAIN,
              font=TITLE_FONT).pack(pady=10)

        form = Frame(frame, bg=BG_MAIN)
        form.pack()

        labels = ["Adopter ID", "Full Name", "Contact", "Address"]
        self.entries = {}

        for i, l in enumerate(labels):
            Label(form, text=l, bg=BG_MAIN, fg=TEXT_MAIN, font=TEXT_FONT)\
                .grid(row=i, column=0, sticky=W, pady=4)
            e = Entry(form, width=30)
            e.grid(row=i, column=1, pady=4)
            self.entries[l] = e

        # Disable ID field
        self.entries["Adopter ID"].config(state="disabled")

        btn = Frame(form, bg=BG_MAIN)
        btn.grid(row=5, columnspan=2, pady=10)

        Button(btn, text="➕ Add", bg=BTN_BG, fg="white",
               font=BTN_FONT, command=self.add).grid(row=0, column=0, padx=5)
        Button(btn, text="✏ Update", bg="#F4A261", fg="white",
               font=BTN_FONT, command=self.update).grid(row=0, column=1, padx=5)
        Button(btn, text="🗑 Delete", bg="#E63946", fg="white",
               font=BTN_FONT, command=self.delete).grid(row=0, column=2, padx=5)

        style = ttk.Style()
        style.configure("Treeview",
                        background="#FFFDF5",
                        foreground=TEXT_MAIN,
                        rowheight=28,
                        fieldbackground="#FFFDF5",
                        font=TEXT_FONT)
        style.configure("Treeview.Heading",
                        background=BG_SIDEBAR,
                        foreground=TEXT_MAIN,
                        font=SUBTITLE_FONT)

        self.table = ttk.Treeview(frame, columns=("ID", "Name", "Contact", "Address"),
                                  show="headings")
        for c in self.table["columns"]:
            self.table.heading(c, text=c)
            self.table.column(c, anchor=CENTER)

        self.table.pack(fill=BOTH, expand=True, pady=10)
        self.table.bind("<<TreeviewSelect>>", self.on_select)

        self.load()

    def load(self):
        self.table.delete(*self.table.get_children())
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM adopters")
        for r in cur.fetchall():
            self.table.insert("", END, values=r)
        conn.close()

        # Clear fields
        for key in self.entries:
            self.entries[key].config(state="normal")
            self.entries[key].delete(0, END)
        self.entries["Adopter ID"].config(state="disabled")

    def add(self):
        full_name = self.entries["Full Name"].get()
        contact = self.entries["Contact"].get()
        address = self.entries["Address"].get()
        if not full_name or not contact or not address:
            messagebox.showerror("Error", "All fields are required")
            return

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO adopters (full_name, contact, address)
            VALUES (%s,%s,%s)
        """, (full_name, contact, address))
        conn.commit()
        conn.close()
        self.load()

    def update(self):
        adopter_id = self.entries["Adopter ID"].get()
        if not adopter_id:
            messagebox.showerror("Error", "Select a row to update")
            return

        full_name = self.entries["Full Name"].get()
        contact = self.entries["Contact"].get()
        address = self.entries["Address"].get()

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE adopters
            SET full_name=%s, contact=%s, address=%s
            WHERE adopter_id=%s
        """, (full_name, contact, address, adopter_id))
        conn.commit()
        conn.close()
        self.load()

    def delete(self):
        adopter_id = self.entries["Adopter ID"].get()
        if not adopter_id:
            messagebox.showerror("Error", "Select a row to delete")
            return
        if not messagebox.askyesno("Confirm", "Delete this adopter?"):
            return

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM adopters WHERE adopter_id=%s", (adopter_id,))
        conn.commit()

        # Reset AUTO_INCREMENT if table is empty
        cur.execute("SELECT COUNT(*) FROM adopters")
        if cur.fetchone()[0] == 0:
            cur.execute("ALTER TABLE adopters AUTO_INCREMENT = 1")
            conn.commit()

        conn.close()
        self.load()

    def on_select(self, event):
        selected = self.table.focus()
        if selected:
            values = self.table.item(selected, "values")
            self.entries["Adopter ID"].config(state="normal")
            self.entries["Adopter ID"].delete(0, END)
            self.entries["Adopter ID"].insert(0, values[0])
            self.entries["Adopter ID"].config(state="disabled")

            self.entries["Full Name"].delete(0, END)
            self.entries["Full Name"].insert(0, values[1])

            self.entries["Contact"].delete(0, END)
            self.entries["Contact"].insert(0, values[2])

            self.entries["Address"].delete(0, END)
            self.entries["Address"].insert(0, values[3])
