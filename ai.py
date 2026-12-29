"""Min-Max sa alfa-beta odsecanjem i heuristikom za Territory Duel."""
from collections import deque

POBEDA = 10 ** 9


class Stanje:
    """Kompaktna kopija GameState (mnogo brža od copy.deepcopy)."""

    def __init__(self, n, boje, vlasnik, region, na_potezu, susedi):
        self.n = n
        self.boje = boje          # boje neutralnih polja, ne menjaju se
        self.vlasnik = vlasnik    # bytearray: 0, 1 ili 2
        self.region = region      # [None, boja P1, boja P2]
        self.na_potezu = na_potezu
        self.susedi = susedi
        self.kraj = False
        self.pobednik = None      # 1, 2 ili 0 (nerešeno)

    @classmethod
    def iz_igre(cls, igra):
        n = igra.n
        polja = [p for red in igra.tabla.polja for p in red]
        region = [None, None, None]
        for p in polja:
            if p.vlasnik and region[p.vlasnik] is None:
                region[p.vlasnik] = p.boja
        susedi = [[x * n + y for x, y in igra.tabla.susedi(i, j)]
                  for i in range(n) for j in range(n)]
        return cls(n, [p.boja for p in polja],
                   bytearray(p.vlasnik for p in polja),
                   region, igra.trenutni_igrac, susedi)

    def analiza(self, igrac):
        """Vraca ({boja: polja koja se osvajaju}, da li se regioni dodiruju)."""
        vlasnik, boje, susedi = self.vlasnik, self.boje, self.susedi
        protivnik = 3 - igrac
        dobici, poseceno, dodir = {}, set(), False
        for i, v in enumerate(vlasnik):
            if v != igrac:
                continue
            for s in susedi[i]:
                if vlasnik[s] == protivnik:
                    dodir = True
                elif vlasnik[s] == 0 and s not in poseceno:
                    boja = boje[s]
                    poseceno.add(s)
                    grupa, stek = dobici.setdefault(boja, []), [s]
                    while stek:
                        a = stek.pop()
                        grupa.append(a)
                        for b in susedi[a]:
                            if b not in poseceno and vlasnik[b] == 0 and boje[b] == boja:
                                poseceno.add(b)
                                stek.append(b)
        return dobici, dodir

    def potezi(self, dobici, dodir):
        """Dozvoljene boje, one koje osvajaju najviše idu prve (bolje odsecanje)."""
        boje = set(dobici)
        if dodir:
            boje.add(self.region[3 - self.na_potezu])
        return sorted(boje, key=lambda b: (-len(dobici.get(b, ())), b))

    def primeni(self, boja, dobici):
        """Novo stanje po istim pravilima kao GameState.odigraj_potez."""
        igrac, protivnik = self.na_potezu, 3 - self.na_potezu
        novo = Stanje(self.n, self.boje, bytearray(self.vlasnik),
                      self.region[:], igrac, self.susedi)
        for i in dobici.get(boja, ()):
            novo.vlasnik[i] = igrac
        novo.region[igrac] = boja
        dobici_posle, dodir = novo.analiza(igrac)
        if dodir and novo.region[protivnik] == boja:
            novo.vlasnik = bytearray(igrac if v == protivnik else v
                                     for v in novo.vlasnik)
        novo._proveri_kraj(dobici_posle, dodir)
        if not novo.kraj:
            novo.na_potezu = protivnik
            novo._proveri_kraj(*novo.analiza(protivnik))
        return novo

    def _proveri_kraj(self, dobici, dodir):
        p1, p2 = self.vlasnik.count(1), self.vlasnik.count(2)
        if p1 == 0 or p2 == 0:
            self.kraj, self.pobednik = True, 2 if p1 == 0 else 1
        elif not dobici and not dodir:
            self.kraj = True
            self.pobednik = 1 if p1 > p2 else 2 if p2 > p1 else 0


def rastojanja(stanje, igrac):
    """BFS: za koliko koraka igrac stiže do svakog neutralnog polja."""
    vlasnik = stanje.vlasnik
    d = [-1] * len(vlasnik)
    red = deque()
    for i, v in enumerate(vlasnik):
        if v == igrac:
            d[i] = 0
            red.append(i)
    while red:
        a = red.popleft()
        for b in stanje.susedi[a]:
            if d[b] < 0 and vlasnik[b] == 0:
                d[b] = d[a] + 1
                red.append(b)
    return d


def proceni(stanje, igrac):
    """Heuristika iz ugla igrača `igrac` (stanje nije zavrsno)."""
    protivnik = 3 - igrac
    moja = stanje.vlasnik.count(igrac)
    njegova = stanje.vlasnik.count(protivnik)

    # Front: neutralna polja uz region (mogcnost daljeg širenja).
    front = {igrac: 0, protivnik: 0}
    for i, v in enumerate(stanje.vlasnik):
        if v == 0:
            for p in front:
                if any(stanje.vlasnik[s] == p for s in stanje.susedi[i]):
                    front[p] += 1

    # Teritorija: polja do kojih neko stize pre drugog.
    teritorija = 0
    for a, b in zip(rastojanja(stanje, igrac), rastojanja(stanje, protivnik)):
        if a > 0 and (b < 0 or a < b):
            teritorija += 1
        elif b > 0 and (a < 0 or b < a):
            teritorija -= 1

    return (10 * (moja - njegova)
            + 3 * (front[igrac] - front[protivnik])
            + 4 * teritorija)


def vrednost(stanje, igrac, dubina, alfa, beta):
    """Alfa-beta: cvor je MAX kada je na potezu `igrac`, inace MIN."""
    if stanje.kraj:
        if stanje.pobednik == 0:
            return 0
        # + dubina: brza pobeda i kasniji poraz su bolji.
        ocena = POBEDA + dubina
        return ocena if stanje.pobednik == igrac else -ocena

    maks = stanje.na_potezu == igrac
    dobici, dodir = stanje.analiza(stanje.na_potezu)

    # Potpuno osvajanje: ako se regioni dodiruju, igrac na potezu uzme
    # boju protivnika i osvaja ceo njegov region.
    if dodir:
        ocena = POBEDA + dubina - 1
        return ocena if maks else -ocena

    if dubina == 0:
        return proceni(stanje, igrac)

    for boja in stanje.potezi(dobici, dodir):
        v = vrednost(stanje.primeni(boja, dobici), igrac, dubina - 1, alfa, beta)
        if maks:
            alfa = max(alfa, v)
        else:
            beta = min(beta, v)
        if alfa >= beta:
            break
    return alfa if maks else beta


def najbolji_potez(igra, max_dubina):
    """Vraca boju (0..k-1) za igraca na potezu, ili None ako nema poteza."""
    stanje = Stanje.iz_igre(igra)
    igrac = stanje.na_potezu
    dobici, dodir = stanje.analiza(igrac)
    potezi = stanje.potezi(dobici, dodir)
    if not potezi:
        return None
    if dodir:
        return stanje.region[3 - igrac]   # trenutna pobeda

    najbolja_boja, alfa = potezi[0], float("-inf")
    for boja in potezi:
        v = vrednost(stanje.primeni(boja, dobici), igrac,
                     max_dubina - 1, alfa, float("inf"))
        if v > alfa:
            najbolja_boja, alfa = boja, v
    return najbolja_boja
