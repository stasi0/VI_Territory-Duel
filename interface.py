
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from game import GameState


BOJE = [
    "#e74c3c",
    "#3498db",
    "#2ecc71",
    "#f1c40f",
    "#9b59b6",
    "#e67e22",
    "#1abc9c",
    "#e84393",
    "#795548",
    "#7f8c8d",
    "#34495e",
    "#d35400",
    "#16a085",
    "#8e44ad",
    "#c0392b"
]

SVETLE_BOJE = {3, 6, 9}

CANVAS = 500


class TerritoryDuelApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("Territory Duel")
        self.geometry("850x850")
        self.resizable(False, False)

        self.game = None
        self.izabrana_boja = None
        self.paleta = BOJE.copy()
        self.kraj_prikazan = False

        self.n_var = tk.StringVar(value="8")
        self.k_var = tk.StringVar(value="5")
        self.prvi_igrac_var = tk.StringVar(value="P1")

        self.napravi_pocetni_prozor()

    def napravi_pocetni_prozor(self):
        self.setup_frame = ttk.Frame(self, padding=20)
        self.setup_frame.pack(fill="x")

        ttk.Label(
            self.setup_frame,
            text="TERRITORY DUEL",
            font=("Arial", 20, "bold")
        ).pack(pady=10)

        ttk.Label(
            self.setup_frame,
            text="Dimenzija table N (2-30):"
        ).pack()

        ttk.Entry(
            self.setup_frame,
            textvariable=self.n_var,
            width=10
        ).pack(pady=5)

        ttk.Label(
            self.setup_frame,
            text="Broj boja K (2-15):"
        ).pack()

        ttk.Entry(
            self.setup_frame,
            textvariable=self.k_var,
            width=10
        ).pack(pady=5)

        ttk.Label(
            self.setup_frame,
            text="Koji igrač igra prvi?"
        ).pack()

        ttk.Combobox(
            self.setup_frame,
            textvariable=self.prvi_igrac_var,
            values=["P1", "P2"],
            state="readonly",
            width=15
        ).pack(pady=5)

        ttk.Button(
            self.setup_frame,
            text="Pokreni novu igru",
            command=self.nova_igra
        ).pack(pady=10)

        ttk.Button(
            self.setup_frame,
            text="Učitaj sačuvanu igru",
            command=self.ucitaj_igru
        ).pack(pady=5)

        self.game_frame = ttk.Frame(self, padding=10)
        self.game_frame.pack()

    def nova_igra(self):
        try:
            n = int(self.n_var.get())
            k = int(self.k_var.get())

            if not 2 <= n <= 30:
                raise ValueError

            if not 2 <= k <= 15:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Greška",
                "N mora biti od 2 do 30, a K od 2 do 15."
            )
            return

        self.paleta = BOJE.copy()

        self.game = GameState(
            n,
            k,
            self.prvi_igrac_var.get()
        )

        self.izabrana_boja = None
        self.kraj_prikazan = False

        self.setup_frame.pack_forget()

        self.prikazi_igru()

    def nazad_na_podesavanja(self):
        for widget in self.game_frame.winfo_children():
            widget.destroy()

        self.setup_frame.pack(fill="x", before=self.game_frame)

    def prikazi_igru(self):
        for widget in self.game_frame.winfo_children():
            widget.destroy()

        self.canvas = tk.Canvas(
            self.game_frame,
            width=CANVAS,
            height=CANVAS,
            background="white"
        )
        self.canvas.pack(pady=5)

        self.info_label = ttk.Label(
            self.game_frame,
            font=("Arial", 11)
        )
        self.info_label.pack(pady=5)

        ttk.Label(
            self.game_frame,
            text="Izaberi boju:"
        ).pack(pady=5)

        self.color_frame = ttk.Frame(self.game_frame)
        self.color_frame.pack()

        self.izabrana_label = ttk.Label(
            self.game_frame,
            text="Nije izabrana nijedna boja."
        )
        self.izabrana_label.pack(pady=5)

        ttk.Button(
            self.game_frame,
            text="Odigraj potez",
            command=self.odigraj_izabranu_boju
        ).pack(pady=5)

        self.rezultat_label = ttk.Label(
            self.game_frame,
            font=("Arial", 11, "bold")
        )
        self.rezultat_label.pack(pady=5)

        self.dozvoljene_label = ttk.Label(
            self.game_frame,
            wraplength=750
        )
        self.dozvoljene_label.pack(pady=5)

        dugmad_frame = ttk.Frame(self.game_frame)
        dugmad_frame.pack(pady=10)

        ttk.Button(
            dugmad_frame,
            text="Sačuvaj igru",
            command=self.sacuvaj_igru
        ).grid(row=0, column=0, padx=5)

        ttk.Button(
            dugmad_frame,
            text="Učitaj igru",
            command=self.ucitaj_igru
        ).grid(row=0, column=1, padx=5)

        ttk.Button(
            dugmad_frame,
            text="Nova igra",
            command=self.nazad_na_podesavanja
        ).grid(row=0, column=2, padx=5)

        self.napravi_dugmice_boje()
        self.osvezi_prikaz()

    def crtaj_tablu(self):
        self.canvas.delete("all")

        n = self.game.n
        tabla = self.game.tabla

        velicina = CANVAS // n
        ukupna_velicina = n * velicina

        pocetak_x = (CANVAS - ukupna_velicina) // 2
        pocetak_y = (CANVAS - ukupna_velicina) // 2

        for i in range(n):
            for j in range(n):

                polje = tabla.polja[i][j]

                x1 = pocetak_x + j * velicina
                y1 = pocetak_y + i * velicina
                x2 = x1 + velicina
                y2 = y1 + velicina

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=self.paleta[polje.boja],
                    outline="black"
                )

                r = max(2, velicina // 6)
                cx = x1 + velicina / 2
                cy = y1 + velicina / 2

                if polje.vlasnik == 1:
                    self.canvas.create_oval(
                        cx - r, cy - r, cx + r, cy + r,
                        fill="black",
                        outline="black"
                    )

                elif polje.vlasnik == 2:
                    self.canvas.create_oval(
                        cx - r, cy - r, cx + r, cy + r,
                        fill="white",
                        outline="black"
                    )

    def prikazi_informacije(self):
        p1 = self.game.tabla.broj_polja(1)
        p2 = self.game.tabla.broj_polja(2)

        igrac = (
            "P1" if self.game.trenutni_igrac == 1 else "P2"
        )

        tekst = (
            f"Na potezu: {igrac} | "
            f"P1: {p1} polja | "
            f"P2: {p2} polja"
        )

        self.info_label.config(text=tekst)

    def napravi_dugmice_boje(self):
        for i in range(self.game.k):

            dugme = tk.Button(
                self.color_frame,
                text=f"Boja {i + 1}",
                background=self.paleta[i],
                foreground=(
                    "black" if i in SVETLE_BOJE else "white"
                ),
                width=10,
                command=lambda b=i: self.izaberi_boju(b)
            )

            dugme.grid(
                row=i // 5,
                column=i % 5,
                padx=4,
                pady=4
            )

    def izaberi_boju(self, boja):
        if self.game.kraj_igre:
            return

        self.izabrana_boja = boja

        self.izabrana_label.config(
            text=f"Izabrana je boja {boja + 1}."
        )

        self.rezultat_label.config(text="")

    def odigraj_izabranu_boju(self):
        if self.game.kraj_igre:
            return

        if self.izabrana_boja is None:
            messagebox.showwarning(
                "Upozorenje",
                "Prvo izaberite boju."
            )
            return

        if not self.game.proveri_potez(self.izabrana_boja):
            self.rezultat_label.config(
                text="Izabrana boja nije dozvoljen potez."
            )
            return

        self.game.odigraj_potez(self.izabrana_boja)

        self.izabrana_boja = None

        self.izabrana_label.config(
            text="Nije izabrana nijedna boja."
        )

        self.rezultat_label.config(
            text="Potez je uspešno odigran."
        )

        self.osvezi_prikaz()

    def prikazi_dozvoljene_boje(self):
        dozvoljene = self.game.dozvoljeni_potezi()

        if dozvoljene:
            tekst = ", ".join(
                f"Boja {boja + 1}" for boja in dozvoljene
            )
        else:
            tekst = "Nema dozvoljenih poteza."

        self.dozvoljene_label.config(
            text=f"Dozvoljene boje: {tekst}"
        )

    def osvezi_prikaz(self):
        self.game.proveri_kraj_igre()

        self.crtaj_tablu()
        self.prikazi_informacije()
        self.prikazi_dozvoljene_boje()

        if self.game.kraj_igre:
            self.prikazi_kraj()


    def prikazi_kraj(self):
        if self.kraj_prikazan:
            return

        self.kraj_prikazan = True

        if self.game.pobednik == "Nerešeno":
            tekst = "Igra je završena nerešeno."
        else:
            tekst = f"Pobednik je {self.game.pobednik}!"

        messagebox.showinfo("Kraj igre", tekst)

    def sacuvaj_igru(self):
        putanja = filedialog.asksaveasfilename(
            title="Sačuvaj igru",
            defaultextension=".json",
            filetypes=[("JSON datoteka", "*.json")]
        )

        if not putanja:
            return

        try:
            self.game.sacuvaj_igru(putanja, self.paleta)

            messagebox.showinfo(
                "Uspešno čuvanje",
                "Igra je uspešno sačuvana."
            )

        except Exception as e:
            messagebox.showerror(
                "Greška",
                f"Igra nije sačuvana.\n{e}"
            )

    def ucitaj_igru(self):
        putanja = filedialog.askopenfilename(
            title="Učitaj igru",
            filetypes=[("JSON datoteka", "*.json")]
        )

        if not putanja:
            return

        try:
            novo_stanje, nova_paleta = GameState.ucitaj_igru(
                putanja
            )

            self.game = novo_stanje
            self.paleta = nova_paleta

            self.n_var.set(str(self.game.n))
            self.k_var.set(str(self.game.k))
            self.prvi_igrac_var.set(
                "P1" if self.game.trenutni_igrac == 1 else "P2"
            )

            self.izabrana_boja = None
            self.kraj_prikazan = False

            self.setup_frame.pack_forget()

            self.prikazi_igru()

            messagebox.showinfo(
                "Uspešno učitavanje",
                "Igra je uspešno učitana."
            )

        except Exception as e:
            messagebox.showerror(
                "Greška",
                f"Datoteka nije ispravna ili nije mogla da se učita.\n{e}"
            )
