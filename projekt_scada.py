import sys
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton
from PyQt5.QtGui import QPainter, QColor, QPen, QFont, QBrush
from PyQt5.QtCore import Qt, QRect, QTimer


#================================
#====     KLASA ZBIORNIK     ====
#================================

class Zbiornik:
    def __init__(self, nazwa, x, y, w, h):
        self.nazwa = nazwa
        self.rect = QRect(x, y, w, h)
        self.poziom = 0.5
        self.kolor_cieczy = QColor(0, 100, 255)

    def rysuj(self, painter):
        rys_poziom = max(0.0, min(1.0, self.poziom))

        # CIECZ
        h_wody = int(self.rect.height() * rys_poziom)
        start_y = self.rect.y() + self.rect.height() - h_wody
        painter.fillRect(self.rect.x(), start_y, self.rect.width(), h_wody, self.kolor_cieczy)
        
        # RAMKA
        painter.setPen(QPen(Qt.black, 3))
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(self.rect)
        
        # PODPIS
        painter.setPen(Qt.black)
        painter.setFont(QFont('Arial', 10))
        procent = int(rys_poziom * 100)
        tekst = f"{self.nazwa} ({procent}%)"
        painter.drawText(self.rect.x(), self.rect.y() - 10, tekst)



#================================
#====      KLASA RURA       =====
#================================

class Rura:
    def __init__(self, punkty):
        self.punkty = punkty
        self.plynie = False

    def rysuj(self, painter):
        kolor = QColor(0, 100, 255) if self.plynie else Qt.gray
        pen = QPen(kolor, 8)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(pen)

        for i in range(len(self.punkty) - 1):
            p1 = self.punkty[i]
            p2 = self.punkty[i+1]
            painter.drawLine(p1[0], p1[1], p2[0], p2[1])



#================================
#====      KLASA POMPA       ====
#================================

class Pompa:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.wlaczone = False

    def rysuj(self, painter):
        kolor = Qt.green if self.wlaczone else Qt.red
        painter.setPen(QPen(Qt.black, 2))
        painter.setBrush(QBrush(kolor))
        painter.drawEllipse(self.x, self.y, 70, 30)
        painter.setPen(Qt.black)
        painter.drawText(self.x + 15, self.y + 20, "Pompa")



#================================
#====     KLASA GRZAŁKA      ====
#================================

class Grzalka:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.wlaczone = False

    def rysuj(self, painter):
        kolor = Qt.red if self.wlaczone else Qt.darkGray
        painter.setPen(QPen(kolor, 4))
        start_x = self.x
        for i in range(4):
            painter.drawLine(start_x, self.y, start_x + 10, self.y + 20)
            painter.drawLine(start_x + 10, self.y + 20, start_x + 20, self.y)
            start_x += 20



#================================
#====      GŁÓWNE OKNO       ====
#================================

class OknoGlowne(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Automatyczna Mieszalnia")
        self.resize(800, 650)

        #=== ZBIORNIKI ===
        self.z1 = Zbiornik("Surowiec A", 50, 50, 100, 150)
        self.z2 = Zbiornik("Surowiec B", 650, 50, 100, 150)
        self.z3 = Zbiornik("Mieszalnik", 350, 250, 120, 160)
        self.z4 = Zbiornik("Produkt", 350, 450, 120, 100)
        
        self.z1.poziom = 1.0
        self.z2.poziom = 1.0
        self.z3.poziom = 0.0
        self.z4.poziom = 0.0

        self.lista_zbiornikow = [self.z1, self.z2, self.z3, self.z4]



        #=== RURY ===
        self.rura_a = Rura([(100, 200), (100, 230), (380, 230), (380, 250)])
        self.rura_b = Rura([(700, 200), (700, 230), (440, 230), (440, 250)])
        self.rura_out = Rura([(410, 410), (410, 450)])
        self.lista_rur = [self.rura_a, self.rura_b, self.rura_out]


        #=== POMPY ===
        self.pompa1 = Pompa(200, 215)
        self.pompa2 = Pompa(570, 215)


        #=== GRZAŁKA ===
        self.grzalka = Grzalka(370, 380)



        #=== AUTOMATYKA ===
        self.timer = QTimer()
        self.timer.timeout.connect(self.aktualizuj_proces)
        
        self.btn_start = QPushButton("START PROCESU", self)
        self.btn_start.setGeometry(350, 20, 120, 40)
        self.btn_start.clicked.connect(self.start_symulacji)

        self.stan_procesu = 0 



    def start_symulacji(self):
        #=== Blokada przycisku ===
        self.btn_start.setEnabled(False)
        self.btn_start.setText("PROCES TRWA...")

        #=== Reset stanów ===
        self.z1.poziom = 1.0
        self.z2.poziom = 1.0
        self.z3.poziom = 0.0
        self.z4.poziom = 0.0
        
        #=== Reset kolorów ===
        self.z1.kolor_cieczy = QColor(0, 100, 255)
        self.z2.kolor_cieczy = QColor(0, 100, 255)
        self.z3.kolor_cieczy = QColor(0, 100, 255)
        self.z4.kolor_cieczy = QColor(0, 100, 255)

        #=== Odpalenie timera ===
        self.stan_procesu = 1
        self.timer.start(50)

    def aktualizuj_proces(self):
        
#======================================
#====     FAZA 1 - NAPEŁNIANIE     ==== 
#======================================

        if self.stan_procesu == 1:
            self.pompa1.wlaczone = True
            self.pompa2.wlaczone = True
            self.rura_a.plynie = True
            self.rura_b.plynie = True
            
            #=== Limitery ===
            # Odejmujemy tylko jesli jest woda (> 0)
            if self.z1.poziom > 0: self.z1.poziom -= 0.005
            if self.z2.poziom > 0: self.z2.poziom -= 0.005
            
            #=== Dodajemy ===
            self.z3.poziom += 0.010

            #=== Zabezpieczenie ===
            self.z1.poziom = max(0.0, self.z1.poziom)
            self.z2.poziom = max(0.0, self.z2.poziom)

            if self.z3.poziom >= 0.8:
                self.stan_procesu = 2
                self.pompa1.wlaczone = False
                self.pompa2.wlaczone = False
                self.rura_a.plynie = False
                self.rura_b.plynie = False



#======================================
#====       FAZA 2 - GRZANIE       ====
#======================================

        elif self.stan_procesu == 2:
            self.grzalka.wlaczone = True
            
            curr = self.z3.kolor_cieczy
            r = min(255, curr.red() + 2)
            g = max(0, curr.green() - 2)
            b = max(0, curr.blue() - 2)
            self.z3.kolor_cieczy = QColor(r, g, b)

            if r >= 250:
                self.stan_procesu = 3
                self.grzalka.wlaczone = False



#======================================
#====     FAZA 3 - OPRÓŻNIANIE     ====
#======================================

        elif self.stan_procesu == 3:
            self.rura_out.plynie = True
            
            if self.z3.poziom > 0:
                self.z3.poziom -= 0.01
                self.z4.poziom += 0.01
                
                # Zabezpieczenie przed ujemnym poziomem w mieszalniku
                self.z3.poziom = max(0.0, self.z3.poziom)
                # Zabezpieczenie przed przelaniem zbiornika 4
                self.z4.poziom = min(1.0, self.z4.poziom)
                
                self.z4.kolor_cieczy = self.z3.kolor_cieczy
            else:
                #=== KONIEC PROCESU ===
                self.stan_procesu = 0
                self.rura_out.plynie = False
                self.timer.stop()
                
                #=== ODBLOKOWANIE PRZYCISKU ===
                self.btn_start.setText("RESTART")
                self.btn_start.setEnabled(True)

        self.update()



    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        for rura in self.lista_rur: rura.rysuj(painter)
        for z in self.lista_zbiornikow: z.rysuj(painter)
        
        self.pompa1.rysuj(painter)
        self.pompa2.rysuj(painter)
        self.grzalka.rysuj(painter)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    okno = OknoGlowne()
    okno.show()
    sys.exit(app.exec_())