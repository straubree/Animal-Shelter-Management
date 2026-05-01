from tkinter import *
from tkinter import ttk
from database import get_connection

class MedicalPage:
    def __init__(self, frame):
        frame.configure(bg="#FFF8DC")

        Label(frame, text="💉 Medical Records",
              font=("Comic Sans MS", 26, "bold"),
              bg="#FFF8DC").pack(pady=15)

        form = Frame(frame, bg="#FFF8DC")
        form.pack()

        labels = ["Record ID", "Animal ID", "Treatment", "Diagnosis", "Vet Name"]
        self.entries = {}

        for i, l in enumerate(labels):
            Label(form, text=l, bg="#FFF8DC")\
                .grid(row=i, column=0, pady=5)
            e = Entry(form, width=30)
            e.grid(row=i, column=1, pady=5)
            self.entries[l] = e

        btn = Frame(form, bg="#FFF8DC")
        btn.grid(row=6, columnspan=2, pady=10)

        Button(btn, text="➕ Add", command=self.add).grid(row=0, column=0, padx=5)
        Button(btn, text="✏ Update", command=self.update).grid(row=0, column=1, padx=5)
        Button(btn, text="🗑 Delete", command=self.delete).grid(row=0, column=2, padx=5)

        style = ttk.Style()
        style.configure("Treeview", rowheight=28)

        self.table = ttk.Treeview(
            frame,
            columns=("ID", "Animal", "Treatment", "Diagnosis", "Date", "Vet"),
            show="headings"
        )

        for c in self.table["columns"]:
            self.table.heading(c, text=c)
            self.table.column(c, anchor=CENTER)

        self.table.pack(fill=BOTH, expand=True, pady=10)
        self.load()

    def load(self):
        self.table.delete(*self.table.get_children())
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT m.record_id, a.name, m.treatment,
                   m.diagnosis, m.treatment_date, m.vet_name
            FROM medical_records m
            JOIN animals a ON m.animal_id=a.animal_id
        """)
        for r in cur.fetchall():
            self.table.insert("", END, values=r)
        conn.close()

    def add(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO medical_records
            (animal_id, treatment, diagnosis, treatment_date, vet_name, recorded_by)
            VALUES (%s,%s,%s,CURDATE(),%s,1)
        """, (
            self.entries["Animal ID"].get(),
            self.entries["Treatment"].get(),
            self.entries["Diagnosis"].get(),
            self.entries["Vet Name"].get()
        ))
        conn.commit()
        conn.close()
        self.load()

    def update(self):
        if not self.entries["Record ID"].get():
            return
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            UPDATE medical_records
            SET treatment=%s, diagnosis=%s, vet_name=%s
            WHERE record_id=%s
        """, (
            self.entries["Treatment"].get(),
            self.entries["Diagnosis"].get(),
            self.entries["Vet Name"].get(),
            self.entries["Record ID"].get()
        ))
        conn.commit()
        conn.close()
        self.load()

    def delete(self):
        if not self.entries["Record ID"].get():
            return
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM medical_records WHERE record_id=%s",
                    (self.entries["Record ID"].get(),))
        conn.commit()
        conn.close()
        self.load()
