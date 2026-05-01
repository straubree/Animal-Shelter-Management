from tkinter import *
from gui.animals import AnimalsPage
from gui.adopters import AdoptersPage
from gui.medical import MedicalPage
from gui.adoption_requests import AdoptionRequestsPage
from gui.styles import *

class Dashboard:
    def __init__(self, root):
        self.root = root

        self.sidebar = Frame(root, bg=BG_SIDEBAR, width=220)
        self.sidebar.pack(side=LEFT, fill=Y)

        self.main = Frame(root, bg=BG_MAIN)
        self.main.pack(side=RIGHT, fill=BOTH, expand=True)

        Label(
            self.sidebar,
            text="🐾 ANIMAL\nSHELTER 🐶",
            bg=BG_SIDEBAR,
            fg=TEXT_MAIN,
            font=TITLE_FONT,
            justify="center"
        ).pack(pady=30)

        self.create_button("🐕 Animals", self.animals)
        self.create_button("👩‍👦 Adopters", self.adopters)
        self.create_button("💉 Medical Records", self.medical)
        self.create_button("🏡 Adoption Requests", self.adoptions)

        self.animals()

    def create_button(self, text, cmd):
        Button(
            self.sidebar,
            text=text,
            font=BTN_FONT,
            bg=BTN_BG,
            fg="white",
            activebackground=BTN_HOVER,
            relief=FLAT,
            width=20,
            command=cmd
        ).pack(pady=8)

    def clear(self):
        for widget in self.main.winfo_children():
            widget.destroy()

    def animals(self):
        self.clear()
        AnimalsPage(self.main)

    def adopters(self):
        self.clear()
        AdoptersPage(self.main)

    def medical(self):
        self.clear()
        MedicalPage(self.main)

    def adoptions(self):
        self.clear()
        AdoptionRequestsPage(self.main)
