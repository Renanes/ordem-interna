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

    # Criar e exibir janela principal (o tema é aplicado pela MainWindow)
    print("Iniciando interface...")
    window = MainWindow()
    window.show()

    print("Aplicação iniciada com sucesso!")

    # Executar loop principal
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
