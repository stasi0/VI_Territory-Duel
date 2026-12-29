import random


class Polje:
    def __init__(self, boja, vlasnik=0):
        self.boja = boja
        self.vlasnik = vlasnik


class Tabla:
    def __init__(self, n, k):
        self.n = n
        self.k = k
        self.polja = []

        self.kreiraj_tablu()

    def kreiraj_tablu(self):
        self.polja = []

        for i in range(self.n):
            red = []

            for j in range(self.n):
                boja = random.randint(0, self.k - 1)
                red.append(Polje(boja))

            self.polja.append(red)

        self.polja[0][0].vlasnik = 1
        self.polja[self.n - 1][self.n - 1].vlasnik = 2

    def susedi(self, red, kolona):
        susedi = []

        if red > 0:
            susedi.append((red - 1, kolona))

        if red < self.n - 1:
            susedi.append((red + 1, kolona))

        if kolona > 0:
            susedi.append((red, kolona - 1))

        if kolona < self.n - 1:
            susedi.append((red, kolona + 1))

        return susedi

    def broj_polja(self, vlasnik):
        broj = 0

        for red in self.polja:
            for polje in red:
                if polje.vlasnik == vlasnik:
                    broj += 1

        return broj
