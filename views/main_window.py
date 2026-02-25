from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from .voluntarios_view import VoluntariosView
from .escalas_view import EscalasView
from .presencas_view import PresencasView
from .relatorios_view import RelatoriosView


class MainWindow(QMainWindow):
    """Janela principal da aplicação."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de Gestão de Escalas - Igreja Sara Ilha")
        self.setMinimumSize(1200, 700)

        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout principal horizontal
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Menu lateral
        sidebar = self._criar_sidebar()
        main_layout.addWidget(sidebar)

        # Área de conteúdo
        self.content_stack = QStackedWidget()
        main_layout.addWidget(self.content_stack, 1)

        # Adicionar views ao stack
        self.voluntarios_view = VoluntariosView()
        self.escalas_view = EscalasView()
        self.presencas_view = PresencasView()
        self.relatorios_view = RelatoriosView()

        self.content_stack.addWidget(self.voluntarios_view)
        self.content_stack.addWidget(self.escalas_view)
        self.content_stack.addWidget(self.presencas_view)
        self.content_stack.addWidget(self.relatorios_view)

        # Selecionar view inicial
        self.content_stack.setCurrentIndex(0)
        self.buttons[0].setChecked(True)

    def _criar_sidebar(self):
        """Cria o menu lateral."""
        sidebar = QFrame()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
            }
            QPushButton {
                background-color: transparent;
                color: white;
                border: none;
                padding: 15px 20px;
                text-align: left;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
            QPushButton:checked {
                background-color: #3498db;
            }
        """)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Cabeçalho
        header = QLabel("Ordem Interna")
        header.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 18px;
                font-weight: bold;
                padding: 20px;
                background-color: #1a252f;
            }
        """)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        # Subtítulo
        subtitle = QLabel("Igreja Sara Ilha")
        subtitle.setStyleSheet("""
            QLabel {
                color: #bdc3c7;
                font-size: 12px;
                padding: 5px 20px 15px 20px;
                background-color: #1a252f;
            }
        """)
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        # Botões de navegação
        self.buttons = []

        menu_items = [
            ("Voluntários", 0),
            ("Escalas", 1),
            ("Presença", 2),
            ("Relatórios", 3),
        ]

        for text, index in menu_items:
            btn = QPushButton(f"  {text}")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=index: self._navegar(idx))
            layout.addWidget(btn)
            self.buttons.append(btn)

        layout.addStretch()

        # Rodapé com versão
        version = QLabel("v1.0.0")
        version.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 10px;
                padding: 10px;
            }
        """)
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version)

        return sidebar

    def _navegar(self, index):
        """Navega para uma view específica."""
        # Desmarcar todos os botões
        for btn in self.buttons:
            btn.setChecked(False)

        # Marcar o botão atual
        self.buttons[index].setChecked(True)

        # Mudar a view
        self.content_stack.setCurrentIndex(index)

        # Atualizar a view se necessário
        current_view = self.content_stack.currentWidget()
        if hasattr(current_view, 'atualizar'):
            current_view.atualizar()
