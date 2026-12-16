"""Otopark doluyken bekleyen araçları bağlı listeyle yönetir."""


class Dugum:
    def __init__(self, plaka):
        self.plaka = plaka
        self.sonraki = None


class BeklemeKuyrugu:
    def __init__(self):
        self._bas = None
        self._son = None
        self._boyut = 0

    def ekle(self, plaka):
        yeni = Dugum(plaka)
        if self._bas is None:
            self._bas = yeni
        else:
            self._son.sonraki = yeni
        self._son = yeni
        self._boyut += 1

    def cikar(self):
        if self.bos_mu():
            raise IndexError("Kuyruk boş")
        plaka = self._bas.plaka
        self._bas = self._bas.sonraki
        self._boyut -= 1
        if self._bas is None:
            self._son = None
        return plaka

    def vazgec(self, plaka):
        if self.bos_mu():
            return False
        if self._bas.plaka == plaka:
            self.cikar()
            return True

        onceki = self._bas
        mevcut = self._bas.sonraki
        while mevcut is not None:
            if mevcut.plaka == plaka:
                # Ayrılan aracı atla.
                onceki.sonraki = mevcut.sonraki
                if mevcut is self._son:
                    self._son = onceki
                self._boyut -= 1
                return True
            onceki = mevcut
            mevcut = mevcut.sonraki
        return False

    def bos_mu(self):
        return self._boyut == 0

    def __len__(self):
        return self._boyut

    def __iter__(self):
        mevcut = self._bas
        while mevcut is not None:
            yield mevcut.plaka
            mevcut = mevcut.sonraki
