from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame, QApplication
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from .voluntarios_view import VoluntariosView
from .escalas_view import EscalasView
from .presencas_view import PresencasView
from .relatorios_view import RelatoriosView
from . import theme


class MainWindow(QMainWindow):
    """Janela principal da aplicação."""

    def __init__(self):
        super().__init__()
        self.dark_mode = False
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

        # Aplicar tema inicial
        self._aplicar_tema()

    def _criar_sidebar(self):
        """Cria o menu lateral."""
        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(220)

        layout = QVBoxLayout(self.sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Cabeçalho
        self.header_label = QLabel("Ordem Interna")
        self.header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.header_label)

        # Subtítulo
        self.subtitle_label = QLabel("Igreja Sara Ilha")
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.subtitle_label)

        # Botões de navegação
        self.buttons = []

        menu_items = [
            ("  Voluntários", 0),
            ("  Escalas", 1),
            ("  Presença", 2),
            ("  Relatórios", 3),
        ]

        for text, index in menu_items:
            btn = QPushButton(text)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=index: self._navegar(idx))
            layout.addWidget(btn)
            self.buttons.append(btn)

        layout.addStretch()

        # Botão de alternância de tema
        self.btn_tema = QPushButton("Modo Escuro")
        self.btn_tema.clicked.connect(self._alternar_tema)
        layout.addWidget(self.btn_tema)

        # Rodapé com versão
        self.version_label = QLabel("v1.0.0")
        self.version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.version_label)

        return self.sidebar

    def _aplicar_tema(self):
        """Aplica o tema atual (claro ou escuro)."""
        theme.set_dark_mode(self.dark_mode)

        app = QApplication.instance()
        app.setStyleSheet(theme.get_global_stylesheet(self.dark_mode))

        # Atualizar sidebar
        self.sidebar.setStyleSheet(theme.get_sidebar_stylesheet(self.dark_mode))
        self.header_label.setStyleSheet(theme.get_header_stylesheet(self.dark_mode))
        self.subtitle_label.setStyleSheet(theme.get_subtitle_stylesheet(self.dark_mode))
        self.version_label.setStyleSheet(theme.get_version_stylesheet(self.dark_mode))
        self.btn_tema.setStyleSheet(theme.get_toggle_stylesheet(self.dark_mode))

        # Atualizar texto do botão
        self.btn_tema.setText("Modo Claro" if self.dark_mode else "Modo Escuro")

    def _alternar_tema(self):
        """Alterna entre modo claro e escuro."""
        self.dark_mode = not self.dark_mode
        self._aplicar_tema()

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
