
import copy
import json
from collections import deque

from board import Tabla, Polje


class GameState:
    def __init__(self, n, k, prvi_igrac="P1", prvi_ucesnik="Čovek"):
        self.n = n
        self.k = k

        self.tabla = Tabla(n, k)

        self.trenutni_igrac = 1 if prvi_igrac == "P1" else 2
        self.prvi_ucesnik = prvi_ucesnik

        self.kraj_igre = False
        self.pobednik = None

    def polja_za_osvajanje(self, boja, igrac):
        """
        Pronalazi sva povezana neutralna polja izabrane boje
        koja igrac može da osvoji.
        """

        tabla = self.tabla
        red = deque()
        posecena = set()
        za_osvajanje = set()

        # U red dodajemo sva polja trenutnog igraca.
        for i in range(self.n):
            for j in range(self.n):
                if tabla.polja[i][j].vlasnik == igrac:
                    red.append((i, j))
                    posecena.add((i, j))

        # Pretraga povezanih polja.
        while red:
            i, j = red.popleft()

            for x, y in tabla.susedi(i, j):
                if (x, y) in posecena:
                    continue

                polje = tabla.polja[x][y]

                if polje.vlasnik == 0 and polje.boja == boja:
                    posecena.add((x, y))
                    za_osvajanje.add((x, y))
                    red.append((x, y))

        return za_osvajanje

    def regioni_se_dodiruju(self):
        """
        Proverava da li postoji susedstvo izmedju P1 i P2.
        """

        for i in range(self.n):
            for j in range(self.n):

                polje = self.tabla.polja[i][j]

                if polje.vlasnik != 1:
                    continue

                for x, y in self.tabla.susedi(i, j):
                    if self.tabla.polja[x][y].vlasnik == 2:
                        return True

        return False

    def dozvoljeni_potezi(self):
        if self.kraj_igre:
            return []

        igrac = self.trenutni_igrac
        protivnik = 2 if igrac == 1 else 1

        boje = set()

        # Boje neutralnih polja koja igrac moze da osvoji.
        for boja in range(self.k):
            if self.polja_za_osvajanje(boja, igrac):
                boje.add(boja)

        # Ako se regioni dodiruju, može se izabrati
        # trenutna boja protivničkog regiona.
        if self.regioni_se_dodiruju():
            for red in self.tabla.polja:
                for polje in red:
                    if polje.vlasnik == protivnik:
                        boje.add(polje.boja)
                        break
                else:
                    continue
                break

        return sorted(boje)

    def moze_da_osvoji(self, boja, igrac):
        protivnik = 2 if igrac == 1 else 1

        if self.polja_za_osvajanje(boja, igrac):
            return True

        if self.regioni_se_dodiruju():
            for red in self.tabla.polja:
                for polje in red:
                    if polje.vlasnik == protivnik:
                        return polje.boja == boja

        return False

    def proveri_potez(self, boja):
        return boja in self.dozvoljeni_potezi()

    def odigraj_potez(self, boja):
        """
        Izvršava potez i menja stanje igre.
        Vraća True ako je potez uspešno izvršen.
        """

        if not self.proveri_potez(boja):
            return False

        igrac = self.trenutni_igrac
        protivnik = 2 if igrac == 1 else 1

        # Pronalazimo neutralna polja koja se osvajaju.
        za_osvajanje = self.polja_za_osvajanje(boja, igrac)

        # Osvajamo pronadjena polja.
        for i, j in za_osvajanje:
            self.tabla.polja[i][j].vlasnik = igrac

        # Menjamo boju svih polja regiona igrača.
        for red in self.tabla.polja:
            for polje in red:
                if polje.vlasnik == igrac:
                    polje.boja = boja

        # Proveravamo da li igrac može da osvoji
        # i protivnički region.
        if self.regioni_se_dodiruju():

            protivnicka_boja = None

            for red in self.tabla.polja:
                for polje in red:
                    if polje.vlasnik == protivnik:
                        protivnicka_boja = polje.boja
                        break

                if protivnicka_boja is not None:
                    break

            if protivnicka_boja == boja:
                for red in self.tabla.polja:
                    for polje in red:
                        if polje.vlasnik == protivnik:
                            polje.vlasnik = igrac
                            polje.boja = boja

        # Provera da li je igra završena.
        self.proveri_kraj_igre()

        # Ako igra nije zavrsena, prelazi se na drugog igrača.
        if not self.kraj_igre:
            self.trenutni_igrac = protivnik
            self.proveri_kraj_igre()

        return True

    def proveri_kraj_igre(self):
        p1 = self.tabla.broj_polja(1)
        p2 = self.tabla.broj_polja(2)

        # Ako P1 više nema nijedno polje.
        if p1 == 0:
            self.kraj_igre = True
            self.pobednik = "P2"
            return True

        # Ako P2 vise nema nijedno polje.
        if p2 == 0:
            self.kraj_igre = True
            self.pobednik = "P1"
            return True

        # Ako trenutni igrac nema dozvoljenih poteza.
        if len(self.dozvoljeni_potezi()) == 0:
            self.kraj_igre = True

            if p1 > p2:
                self.pobednik = "P1"
            elif p2 > p1:
                self.pobednik = "P2"
            else:
                self.pobednik = "Nerešeno"

            return True

        return False

    def nova_stanja(self):
        """
        Za svaku dozvoljenu boju generiše novo stanje igre.
        Koristi se u narednoj fazi za algoritme pretrage.
        """

        nova_stanja = []

        for boja in self.dozvoljeni_potezi():
            novo_stanje = copy.deepcopy(self)
            novo_stanje.odigraj_potez(boja)
            nova_stanja.append(novo_stanje)

        return nova_stanja

    def sacuvaj_igru(self, putanja, paleta):
        """
        Čuva trenutno stanje igre u JSON datoteku.
        """

        podaci = {
            "n": self.n,
            "k": self.k,
            "palette": {
                str(i): paleta[i] for i in range(self.k)
            },
            "board": [
                [
                    [polje.boja, polje.vlasnik]
                    for polje in red
                ]
                for red in self.tabla.polja
            ],
            "current_player": self.trenutni_igrac
        }

        with open(putanja, "w", encoding="utf-8") as fajl:
            json.dump(podaci, fajl, ensure_ascii=False, indent=4)

    @staticmethod
    def ucitaj_igru(putanja):
        """
        Učitava i proverava stanje igre iz JSON datoteke.
        """

        with open(putanja, "r", encoding="utf-8") as fajl:
            podaci = json.load(fajl)

        n = podaci["n"]
        k = podaci["k"]
        tabla_podaci = podaci["board"]
        paleta_podaci = podaci["palette"]
        trenutni_igrac = podaci["current_player"]

        if not isinstance(n, int) or not 2 <= n <= 30:
            raise ValueError("Neispravna dimenzija table.")

        if not isinstance(k, int) or not 2 <= k <= 15:
            raise ValueError("Neispravan broj boja.")

        if trenutni_igrac not in (1, 2):
            raise ValueError("Neispravan trenutni igrač.")

        if not isinstance(tabla_podaci, list) or len(tabla_podaci) != n:
            raise ValueError("Neispravna tabla.")

        if not isinstance(paleta_podaci, dict) or len(paleta_podaci) != k:
            raise ValueError("Neispravna paleta boja.")

        for i in range(k):
            if str(i) not in paleta_podaci:
                raise ValueError("Nedostaje boja u paleti.")

            if not isinstance(paleta_podaci[str(i)], str):
                raise ValueError("Neispravna vrednost boje.")

        for red in tabla_podaci:
            if not isinstance(red, list) or len(red) != n:
                raise ValueError("Neispravna dimenzija reda.")

            for polje in red:
                if not isinstance(polje, list) or len(polje) != 2:
                    raise ValueError("Neispravan zapis polja.")

                boja, vlasnik = polje

                if type(boja) is not int or not 0 <= boja < k:
                    raise ValueError("Neispravna boja polja.")

                if type(vlasnik) is not int or vlasnik not in (0, 1, 2):
                    raise ValueError("Neispravan vlasnik polja.")

        novo_stanje = GameState.__new__(GameState)

        novo_stanje.n = n
        novo_stanje.k = k
        novo_stanje.tabla = Tabla.__new__(Tabla)
        novo_stanje.tabla.n = n
        novo_stanje.tabla.k = k

        novo_stanje.tabla.polja = [
            [
                Polje(boja, vlasnik)
                for boja, vlasnik in red
            ]
            for red in tabla_podaci
        ]

        novo_stanje.trenutni_igrac = trenutni_igrac
        novo_stanje.prvi_ucesnik = "Čovek"
        novo_stanje.kraj_igre = False
        novo_stanje.pobednik = None

        novo_stanje.proveri_kraj_igre()

        paleta = [
            paleta_podaci[str(i)]
            for i in range(k)
        ]

        return novo_stanje, paleta
