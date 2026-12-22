"""Ponto de entrada do .exe gerado pelo PyInstaller.

Para gerar o .exe no Windows:
    pip install pyinstaller
    pyinstaller --onefile --name InventarioDeMaquinas executavel.py
O arquivo fica em dist/InventarioDeMaquinas.exe
"""

from inventario.__main__ import rodar_executavel

if __name__ == "__main__":
    raise SystemExit(rodar_executavel())
