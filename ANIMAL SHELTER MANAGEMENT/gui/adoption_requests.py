from tkinter import *
from tkinter import ttk, messagebox
from database import get_connection

class AdoptionRequestsPage:
    def __init__(self, frame):
        frame.configure(bg="#FFF8DC")

        Label(frame, text="🏡 Adoption Requests",
              font=("Comic Sans MS", 26, "bold"),
              bg="#FFF8DC").pack(pady=15)

        form = Frame(frame, bg="#FFF8DC")
        form.pack()

        labels = ["Request ID", "Animal", "Adopter", "Status"]
        self.entries = {}

        for i, l in enumerate(labels):
            Label(form, text=l, bg="#FFF8DC").grid(row=i, column=0, pady=5)

            if l == "Animal":
                self.entries[l] = ttk.Combobox(form, width=27, state="readonly")
            elif l == "Adopter":
                self.entries[l] = ttk.Combobox(form, width=27, state="readonly")
            else:
                self.entries[l] = Entry(form, width=30)

            self.entries[l].grid(row=i, column=1, pady=5)

        # Disable ID field
        self.entries["Request ID"].config(state="disabled")

        btn = Frame(form, bg="#FFF8DC")
        btn.grid(row=5, columnspan=2, pady=10)

        Button(btn, text="➕ Add", command=self.add).grid(row=0, column=0, padx=5)
        Button(btn, text="✏ Update", command=self.update).grid(row=0, column=1, padx=5)
        Button(btn, text="🗑 Delete", command=self.delete).grid(row=0, column=2, padx=5)

        style = ttk.Style()
        style.configure("Treeview", rowheight=28)

        self.table = ttk.Treeview(
            frame,
            columns=("ID", "Animal", "Adopter", "Date", "Status"),
            show="headings"
        )

        for c in self.table["columns"]:
            self.table.heading(c, text=c)
            self.table.column(c, anchor=CENTER)

        self.table.pack(fill=BOTH, expand=True, pady=10)
        self.table.bind("<<TreeviewSelect>>", self.on_select)

        self.load()

    # Fetch animals and adopters for Comboboxes
    def get_animals(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT animal_id, name FROM animals")
        animals = [f"{row[0]} - {row[1]}" for row in cur.fetchall()]
        conn.close()
        return animals

    def get_adopters(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT adopter_id, full_name FROM adopters")
        adopters = [f"{row[0]} - {row[1]}" for row in cur.fetchall()]
        conn.close()
        return adopters

    def load(self):
        # Populate table
        self.table.delete(*self.table.get_children())
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT r.request_id, a.name, d.full_name,
                   r.request_date, r.status
            FROM adoption_requests r
            JOIN animals a ON r.animal_id=a.animal_id
            JOIN adopters d ON r.adopter_id=d.adopter_id
        """)
        for r in cur.fetchall():
            self.table.insert("", END, values=r)
        conn.close()

        # Populate Comboboxes
        self.entries["Animal"]["values"] = self.get_animals()
        self.entries["Adopter"]["values"] = self.get_adopters()

        # Clear fields
        for key in self.entries:
            self.entries[key].config(state="normal")
            if key in ["Animal", "Adopter"]:
                self.entries[key].set("")
            else:
                self.entries[key].delete(0, END)
        self.entries["Request ID"].config(state="disabled")

    def add(self):
        animal = self.entries["Animal"].get()
        adopter = self.entries["Adopter"].get()
        status = self.entries["Status"].get()

        if not animal or not adopter or not status:
            messagebox.showerror("Error", "All fields are required")
            return

        # Extract numeric IDs
        animal_id = int(animal.split(" - ")[0])
        adopter_id = int(adopter.split(" - ")[0])

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("""
                INSERT INTO adoption_requests
                (animal_id, adopter_id, request_date, status)
                VALUES (%s,%s,CURDATE(),%s)
            """, (animal_id, adopter_id, status))
            conn.commit()
        except Exception as e:
            messagebox.showerror("Error", f"Cannot add request:\n{e}")
        finally:
            conn.close()
            self.load()

    def update(self):
        request_id = self.entries["Request ID"].get()
        if not request_id:
            messagebox.showerror("Error", "Select a row to update")
            return
        status = self.entries["Status"].get()
        if not status:
            messagebox.showerror("Error", "Status cannot be empty")
            return

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE adoption_requests
            SET status=%s
            WHERE request_id=%s
        """, (status, request_id))
        conn.commit()
        conn.close()
        self.load()

    def delete(self):
        request_id = self.entries["Request ID"].get()
        if not request_id:
            messagebox.showerror("Error", "Select a row to delete")
            return
        if not messagebox.askyesno("Confirm", "Delete this adoption request?"):
            return

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("DELETE FROM adoption_requests WHERE request_id=%s", (request_id,))
            conn.commit()

            # Reset AUTO_INCREMENT if table is empty
            cur.execute("SELECT COUNT(*) FROM adoption_requests")
            if cur.fetchone()[0] == 0:
                cur.execute("ALTER TABLE adoption_requests AUTO_INCREMENT = 1")
                conn.commit()

        except Exception as e:
            messagebox.showerror("Error", f"Cannot delete request:\n{e}")
        finally:
            conn.close()
            self.load()

    def on_select(self, event):
        selected = self.table.focus()
        if selected:
            values = self.table.item(selected, "values")
            self.entries["Request ID"].config(state="normal")
            self.entries["Request ID"].delete(0, END)
            self.entries["Request ID"].insert(0, values[0])
            self.entries["Request ID"].config(state="disabled")

            self.entries["Animal"].set(f"{self.get_id_by_name('animals', values[1])} - {values[1]}")
            self.entries["Adopter"].set(f"{self.get_id_by_name('adopters', values[2])} - {values[2]}")
            self.entries["Status"].delete(0, END)
            self.entries["Status"].insert(0, values[4])

    # Helper to get ID by name (for selecting in Combobox)
    def get_id_by_name(self, table, name):
        conn = get_connection()
        cur = conn.cursor()
        if table == "animals":
            cur.execute("SELECT animal_id FROM animals WHERE name=%s", (name,))
        else:
            cur.execute("SELECT adopter_id FROM adopters WHERE full_name=%s", (name,))
        result = cur.fetchone()
        conn.close()
        return result[0] if result else 0
