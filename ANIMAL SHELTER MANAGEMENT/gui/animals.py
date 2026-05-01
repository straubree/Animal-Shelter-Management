from tkinter import *
from tkinter import ttk, messagebox
from database import get_connection
from gui.styles import *

class AnimalsPage:
    def __init__(self, frame):
        Label(frame, text="🐕 Animals", bg=BG_MAIN, fg=TEXT_MAIN,
              font=TITLE_FONT).pack(pady=10)

        form = Frame(frame, bg=BG_MAIN)
        form.pack()

        labels = ["Animal ID", "Name", "Species", "Age", "Gender", "Status"]
        self.entries = {}

        for i, l in enumerate(labels):
            Label(form, text=l, bg=BG_MAIN, fg=TEXT_MAIN,
                  font=TEXT_FONT).grid(row=i, column=0, sticky=W, pady=4)
            e = Entry(form, width=30)
            e.grid(row=i, column=1, pady=4)
            self.entries[l] = e

        # Disable ID for Add
        self.entries["Animal ID"].config(state="disabled")

        btn = Frame(form, bg=BG_MAIN)
        btn.grid(row=7, columnspan=2, pady=10)

        Button(btn, text="➕ Add", bg=BTN_BG, fg="white",
               font=BTN_FONT, command=self.add).grid(row=0, column=0, padx=5)
        Button(btn, text="✏ Update", bg="#F4A261", fg="white",
               font=BTN_FONT, command=self.update).grid(row=0, column=1, padx=5)
        Button(btn, text="🗑 Delete", bg="#E63946", fg="white",
               font=BTN_FONT, command=self.delete).grid(row=0, column=2, padx=5)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#FFFDF5",
                        foreground=TEXT_MAIN, rowheight=28,
                        fieldbackground="#FFFDF5", font=TEXT_FONT)
        style.configure("Treeview.Heading", background=BG_SIDEBAR,
                        foreground=TEXT_MAIN, font=SUBTITLE_FONT)
        style.map("Treeview", background=[("selected", "#F9C74F")])

        self.table = ttk.Treeview(frame, columns=("ID", "Name", "Species", "Age", "Gender", "Status"),
                                  show="headings")
        for col in self.table["columns"]:
            self.table.heading(col, text=col)
            self.table.column(col, anchor=CENTER)

        self.table.pack(fill=BOTH, expand=True, pady=10)
        self.table.bind("<<TreeviewSelect>>", self.on_select)

        self.load()

    # ---------------- DATABASE ----------------
    def load(self):
        self.table.delete(*self.table.get_children())
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT a.animal_id, a.name, s.species_name, a.age, a.gender, a.status
            FROM animals a
            JOIN species s ON a.species_id = s.species_id
        """)
        for r in cur.fetchall():
            self.table.insert("", END, values=r)
        conn.close()
        # Clear fields
        for key in self.entries:
            self.entries[key].config(state="normal")
            self.entries[key].delete(0, END)
        self.entries["Animal ID"].config(state="disabled")

    # ---------------- CRUD ----------------
    def get_species_id(self, species_name, cur):
        cur.execute("SELECT species_id FROM species WHERE species_name=%s", (species_name,))
        row = cur.fetchone()
        if row:
            return row[0]
        cur.execute("INSERT INTO species (species_name) VALUES (%s)", (species_name,))
        return cur.lastrowid

    def add(self):
        if not self.entries["Name"].get() or not self.entries["Species"].get():
            return
        conn = get_connection()
        cur = conn.cursor()
        species_id = self.get_species_id(self.entries["Species"].get(), cur)
        cur.execute("""
            INSERT INTO animals
            (name, species_id, age, gender, rescue_date, status, rescued_by)
            VALUES (%s,%s,%s,%s,CURDATE(),%s,1)
        """, (self.entries["Name"].get(), species_id, self.entries["Age"].get(),
              self.entries["Gender"].get(), self.entries["Status"].get()))
        conn.commit()
        conn.close()
        self.load()

    def update(self):
        animal_id = self.entries["Animal ID"].get()
        if not animal_id:
            messagebox.showerror("Error", "Select a row to update")
            return
        conn = get_connection()
        cur = conn.cursor()
        species_id = self.get_species_id(self.entries["Species"].get(), cur)
        cur.execute("""
            UPDATE animals
            SET name=%s, species_id=%s, age=%s, gender=%s, status=%s
            WHERE animal_id=%s
        """, (self.entries["Name"].get(), species_id, self.entries["Age"].get(),
              self.entries["Gender"].get(), self.entries["Status"].get(), animal_id))
        conn.commit()
        conn.close()
        self.load()

    def delete(self):
        animal_id = self.entries["Animal ID"].get()
        if not animal_id:
            messagebox.showerror("Error", "Select a row to delete")
            return
        if not messagebox.askyesno("Confirm", "Delete this animal?"):
            return
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM animals WHERE animal_id=%s", (animal_id,))
        conn.commit()
        conn.close()
        self.load()

    # ---------------- ROW SELECTION ----------------
    def on_select(self, event):
        selected = self.table.focus()
        if selected:
            values = self.table.item(selected, "values")
            self.entries["Animal ID"].config(state="normal")
            self.entries["Animal ID"].delete(0, END)
            self.entries["Animal ID"].insert(0, values[0])
            self.entries["Animal ID"].config(state="disabled")

            keys = ["Name", "Species", "Age", "Gender", "Status"]
            for i, key in enumerate(keys):
                self.entries[key].delete(0, END)
                self.entries[key].insert(0, values[i+1])
