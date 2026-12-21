from PySide6.QtWidgets import QApplication
from PySide6.QtQml import QQmlApplicationEngine

import os
import sys

from dotenv import load_dotenv

from Core.Aurora import Aurora

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    engine = QQmlApplicationEngine()

    aurora = Aurora()

    engine.rootContext().setContextProperty("aurora", aurora.bridge)
    engine.load(os.path.join(BASE_DIR, "Interfaz", "Main.qml"))

    if not engine.rootObjects():
        sys.exit(-1)

    aurora.iniciar()

    app.aboutToQuit.connect(aurora.detener)

    sys.exit(app.exec())
