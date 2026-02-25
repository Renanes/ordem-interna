"""
Sistema de Gestão de Escalas - Igreja Sara Ilha
Ministério de Ordem Interna

Aplicação desktop para gerenciamento de escalas de voluntários.
"""

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont

from database.connection import init_database, seed_dados_exemplo
from views.main_window import MainWindow


def main():
    """Função principal da aplicação."""
    # Inicializar banco de dados
    print("Inicializando banco de dados...")
    init_database()

    # Inserir dados de exemplo (apenas na primeira execução)
    print("Verificando dados de exemplo...")
    seed_dados_exemplo()

    # Criar aplicação Qt
    app = QApplication(sys.argv)

    # Configurar fonte padrão
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Configurar estilo global
    app.setStyleSheet("""
        QMainWindow {
            background-color: #ecf0f1;
        }
        QGroupBox {
            font-weight: bold;
            border: 1px solid #bdc3c7;
            border-radius: 5px;
            margin-top: 10px;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
        }
        QTableWidget {
            gridline-color: #dee2e6;
            border: 1px solid #bdc3c7;
            border-radius: 5px;
        }
        QTableWidget::item {
            padding: 5px;
        }
        QHeaderView::section {
            background-color: #3498db;
            color: white;
            padding: 8px;
            border: none;
            font-weight: bold;
        }
        QComboBox {
            padding: 5px 10px;
            border: 1px solid #bdc3c7;
            border-radius: 3px;
            background-color: white;
        }
        QComboBox:hover {
            border-color: #3498db;
        }
        QLineEdit {
            padding: 5px 10px;
            border: 1px solid #bdc3c7;
            border-radius: 3px;
            background-color: white;
        }
        QLineEdit:focus {
            border-color: #3498db;
        }
        QPushButton {
            padding: 8px 15px;
            border-radius: 5px;
            border: 1px solid #bdc3c7;
            background-color: white;
        }
        QPushButton:hover {
            background-color: #ecf0f1;
        }
        QDateEdit {
            padding: 5px 10px;
            border: 1px solid #bdc3c7;
            border-radius: 3px;
            background-color: white;
        }
        QSpinBox {
            padding: 5px 10px;
            border: 1px solid #bdc3c7;
            border-radius: 3px;
            background-color: white;
        }
        QCheckBox {
            spacing: 8px;
        }
        QCheckBox::indicator {
            width: 18px;
            height: 18px;
        }
    """)

    # Criar e exibir janela principal
    print("Iniciando interface...")
    window = MainWindow()
    window.show()

    print("Aplicação iniciada com sucesso!")

    # Executar loop principal
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
