"""Partija covek protiv racunara: prosiruje postojeci interfejs."""
import tkinter as tk
from tkinter import messagebox, ttk

from ai import najbolji_potez
from interface import TerritoryDuelApp


class IgraProtivRacunara(TerritoryDuelApp):

    def napravi_pocetni_prozor(self):
        self.ucesnik_var = tk.StringVar(value="Čovek")
        self.dubina_var = tk.StringVar(value="4")
        self.racunar = 2
        self.zakazano = None
        super().napravi_pocetni_prozor()

        ttk.Label(self.setup_frame, text="Ko je prvi na potezu?").pack()
        ttk.Combobox(self.setup_frame, textvariable=self.ucesnik_var,
                     values=["Čovek", "Računar"], state="readonly",
                     width=15).pack(pady=5)
        ttk.Label(self.setup_frame, text="Dubina pretrage (1-8):").pack()
        ttk.Spinbox(self.setup_frame, from_=1, to=8, state="readonly",
                    textvariable=self.dubina_var, width=8).pack(pady=5)

    def prikazi_igru(self):
        trenutni = self.game.trenutni_igrac
        self.racunar = (trenutni if self.ucesnik_var.get() == "Računar"
                        else 3 - trenutni)
        super().prikazi_igru()

    def otkazi(self):
        if self.zakazano is not None:
            self.after_cancel(self.zakazano)
            self.zakazano = None

    def nazad_na_podesavanja(self):
        self.otkazi()
        super().nazad_na_podesavanja()

    def osvezi_prikaz(self):
        self.otkazi()
        super().osvezi_prikaz()
        if not self.game.kraj_igre and self.game.trenutni_igrac == self.racunar:
            self.zakazano = self.after(500, self.potez_racunara)

    def naziv(self, igrac):
        uloga = "Računar" if igrac == self.racunar else "Čovek"
        return f"P{igrac} ({uloga})"

    def prikazi_informacije(self):
        self.info_label.config(text=(
            f"Na potezu: {self.naziv(self.game.trenutni_igrac)} | "
            f"{self.naziv(1)}: {self.game.tabla.broj_polja(1)} polja | "
            f"{self.naziv(2)}: {self.game.tabla.broj_polja(2)} polja"
        ))

    def prikazi_kraj(self):
        if self.kraj_prikazan:
            return

        self.kraj_prikazan = True

        if self.game.pobednik == "Nerešeno":
            tekst = "Igra je završena nerešeno."
        else:
            igrac = 1 if self.game.pobednik == "P1" else 2
            tekst = f"Pobednik je {self.naziv(igrac)}!"

        messagebox.showinfo("Kraj igre", tekst)

    def odigraj_izabranu_boju(self):
        if self.game.trenutni_igrac != self.racunar:
            super().odigraj_izabranu_boju()

    def potez_racunara(self):
        self.zakazano = None
        boja = najbolji_potez(self.game, int(self.dubina_var.get()))
        if boja is None:
            return
        self.game.odigraj_potez(boja)
        self.osvezi_prikaz()
        self.rezultat_label.config(text=f"Računar je izabrao boju {boja + 1}.")