import sys
import json
from pathlib import Path
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit,
    QComboBox, QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox
)
from PyQt5.QtGui import QDoubleValidator
from PyQt5.QtCore import Qt, QLocale


class Konvertor(QWidget):
    def __init__(self):
        super().__init__()
        self.kurslar = {}
        self.interfeys()
        self.malumot_yuklash()

    def interfeys(self):
        self.setWindowTitle("Valyuta konvertatsiya dasturi")
        self.resize(430, 300)

        asosiy = QVBoxLayout()
        asosiy.setSpacing(14)
        asosiy.setContentsMargins(20, 20, 20, 20)

        qator1 = QHBoxLayout()
        self.summa_matn = QLabel("So'm miqdorini kiriting:")
        self.summa_kiritish = QLineEdit()
        self.summa_kiritish.setPlaceholderText("Masalan: 1000")

        tekshiruvchi = QDoubleValidator(0.0, 999999999999.0, 4, self)
        tekshiruvchi.setNotation(QDoubleValidator.StandardNotation)
        tekshiruvchi.setLocale(QLocale(QLocale.C))
        self.summa_kiritish.setValidator(tekshiruvchi)

        qator1.addWidget(self.summa_matn)
        qator1.addWidget(self.summa_kiritish)

        qator2 = QHBoxLayout()
        self.valyuta_matn = QLabel("Valyutani tanlang:")
        self.valyuta_royxat = QComboBox()
        qator2.addWidget(self.valyuta_matn)
        qator2.addWidget(self.valyuta_royxat)

        qator3 = QHBoxLayout()
        self.ogir_tugma = QPushButton("O'gir")
        self.ogir_tugma.setFixedWidth(100)
        self.ogir_tugma.clicked.connect(self.hisoblash)
        qator3.addStretch()
        qator3.addWidget(self.ogir_tugma)

        self.natija = QLabel("Natija:")
        self.natija.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        asosiy.addLayout(qator1)
        asosiy.addLayout(qator2)
        asosiy.addLayout(qator3)
        asosiy.addWidget(self.natija)
        asosiy.addStretch()

        self.setLayout(asosiy)

    def malumot_yuklash(self):
        yoli = Path("data") / "rates.json"

        if not yoli.exists():
            QMessageBox.critical(self, "Xatolik", f"Fayl topilmadi:\n{yoli}")
            return

        try:
            with yoli.open("r", encoding="utf-8") as fayl:
                json_data = json.load(fayl)

            for v in json_data.get("valyutalar", []):
                kod = v.get("kod")
                kurs = v.get("kurs")
                if kod and kurs:
                    self.kurslar[kod] = float(kurs)
                    self.valyuta_royxat.addItem(kod)
        except Exception as xato:
            QMessageBox.critical(self, "Xatolik", f"Kurslarni o'qishda xatolik:\n{xato}")

    def hisoblash(self):
        qiymat = self.summa_kiritish.text().strip()

        if not qiymat:
            QMessageBox.warning(self, "Xatolik", "So'm miqdorini kiriting!")
            return

        try:
            summa = float(qiymat)
            if summa <= 0:
                QMessageBox.warning(self, "Xatolik", "Musbat son kiriting!")
                return
        except ValueError:
            QMessageBox.warning(self, "Xatolik", "Faqat raqam kiritish mumkin!")
            return

        tanlangan = self.valyuta_royxat.currentText()
        if tanlangan not in self.kurslar:
            QMessageBox.warning(self, "Xatolik", "Valyuta kursi topilmadi!")
            return

        javob = summa / self.kurslar[tanlangan]
        self.natija.setText(f"Natija: {summa} so'm = {javob:.2f} {tanlangan}")


if __name__ == "__main__":
    dastur = QApplication(sys.argv)
    oyna = Konvertor()
    oyna.show()
    sys.exit(dastur.exec_())