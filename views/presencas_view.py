from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QComboBox, QLabel, QMessageBox, QGroupBox, QCheckBox,
    QLineEdit, QScrollArea, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from datetime import date
from database.models import (
    EscalaModel, EscalaVoluntarioModel, PresencaModel
)


class PresencasView(QWidget):
    """View para registro de presenças."""

    def __init__(self):
        super().__init__()
        self.escala_atual = None
        self.checkboxes = {}
        self.justificativas = {}
        self._setup_ui()
        self._carregar_escalas()

    def _setup_ui(self):
        """Configura a interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Cabeçalho
        header_layout = QHBoxLayout()

        titulo = QLabel("Registro de Presença")
        titulo.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        header_layout.addWidget(titulo)

        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Seleção de escala
        selecao_group = QGroupBox("Selecionar Escala")
        selecao_layout = QHBoxLayout(selecao_group)

        selecao_layout.addWidget(QLabel("Escala:"))
        self.combo_escalas = QComboBox()
        self.combo_escalas.setMinimumWidth(300)
        self.combo_escalas.currentIndexChanged.connect(self._escala_selecionada)
        selecao_layout.addWidget(self.combo_escalas)

        selecao_layout.addStretch()

        self.info_label = QLabel("")
        self.info_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        selecao_layout.addWidget(self.info_label)

        layout.addWidget(selecao_group)

        # Área de voluntários
        self.voluntarios_group = QGroupBox("Voluntários Escalados")
        voluntarios_layout = QVBoxLayout(self.voluntarios_group)

        # Scroll area para lista de voluntários
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.voluntarios_container = QWidget()
        self.voluntarios_layout = QVBoxLayout(self.voluntarios_container)
        self.voluntarios_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        scroll.setWidget(self.voluntarios_container)
        voluntarios_layout.addWidget(scroll)

        layout.addWidget(self.voluntarios_group)

        # Botões
        btn_layout = QHBoxLayout()

        btn_marcar_todos = QPushButton("Marcar Todos Presentes")
        btn_marcar_todos.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        btn_marcar_todos.clicked.connect(self._marcar_todos)
        btn_layout.addWidget(btn_marcar_todos)

        btn_desmarcar_todos = QPushButton("Desmarcar Todos")
        btn_desmarcar_todos.clicked.connect(self._desmarcar_todos)
        btn_layout.addWidget(btn_desmarcar_todos)

        btn_layout.addStretch()

        btn_salvar = QPushButton("Salvar Presenças")
        btn_salvar.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
        """)
        btn_salvar.clicked.connect(self._salvar_presencas)
        btn_layout.addWidget(btn_salvar)

        layout.addLayout(btn_layout)

    def _carregar_escalas(self):
        """Carrega as escalas disponíveis no combo."""
        self.combo_escalas.clear()
        self.combo_escalas.addItem("-- Selecione uma escala --", None)

        # Buscar escalas dos últimos meses
        hoje = date.today()
        for mes_offset in range(3):  # Últimos 3 meses
            mes = hoje.month - mes_offset
            ano = hoje.year
            if mes <= 0:
                mes += 12
                ano -= 1

            escalas = EscalaModel.listar(mes=mes, ano=ano)
            for escala in escalas:
                data_formatada = date.fromisoformat(escala['data']).strftime('%d/%m/%Y')
                texto = f"{data_formatada} - {escala['descricao'] or 'Sem descrição'}"
                self.combo_escalas.addItem(texto, escala['id'])

    def _escala_selecionada(self):
        """Chamado quando uma escala é selecionada."""
        escala_id = self.combo_escalas.currentData()

        # Limpar lista atual
        while self.voluntarios_layout.count():
            child = self.voluntarios_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        self.checkboxes = {}
        self.justificativas = {}

        if not escala_id:
            self.escala_atual = None
            self.info_label.setText("")
            return

        self.escala_atual = EscalaModel.buscar_por_id(escala_id)

        # Buscar voluntários escalados
        atribuicoes = EscalaVoluntarioModel.listar_por_escala(escala_id)

        if not atribuicoes:
            self.info_label.setText("Nenhum voluntário escalado para esta data")
            return

        self.info_label.setText(f"{len(atribuicoes)} voluntário(s) escalado(s)")

        # Criar linha para cada voluntário
        for atrib in atribuicoes:
            frame = QFrame()
            frame.setStyleSheet("""
                QFrame {
                    background-color: #f8f9fa;
                    border-radius: 5px;
                    padding: 5px;
                    margin: 2px;
                }
            """)
            row_layout = QHBoxLayout(frame)

            # Checkbox de presença
            checkbox = QCheckBox()
            checkbox.setStyleSheet("QCheckBox { font-size: 16px; }")
            row_layout.addWidget(checkbox)
            self.checkboxes[atrib['voluntario_id']] = checkbox

            # Nome e posição
            nome_label = QLabel(f"<b>{atrib['voluntario_nome']}</b> - {atrib['posicao_nome']}")
            nome_label.setMinimumWidth(300)
            row_layout.addWidget(nome_label)

            # Campo de justificativa
            row_layout.addWidget(QLabel("Justificativa:"))
            justificativa = QLineEdit()
            justificativa.setPlaceholderText("Se ausente, informe o motivo")
            justificativa.setMinimumWidth(250)
            row_layout.addWidget(justificativa)
            self.justificativas[atrib['voluntario_id']] = justificativa

            row_layout.addStretch()

            self.voluntarios_layout.addWidget(frame)

            # Carregar presença existente
            presenca = PresencaModel.buscar_presenca(escala_id, atrib['voluntario_id'])
            if presenca:
                checkbox.setChecked(presenca['presente'] == 1)
                if presenca['justificativa']:
                    justificativa.setText(presenca['justificativa'])

    def _marcar_todos(self):
        """Marca todos como presentes."""
        for checkbox in self.checkboxes.values():
            checkbox.setChecked(True)

    def _desmarcar_todos(self):
        """Desmarca todos."""
        for checkbox in self.checkboxes.values():
            checkbox.setChecked(False)

    def _salvar_presencas(self):
        """Salva as presenças registradas."""
        if not self.escala_atual:
            QMessageBox.warning(self, "Aviso", "Selecione uma escala primeiro.")
            return

        for voluntario_id, checkbox in self.checkboxes.items():
            presente = checkbox.isChecked()
            justificativa = self.justificativas[voluntario_id].text().strip()

            PresencaModel.registrar(
                self.escala_atual['id'],
                voluntario_id,
                presente,
                justificativa
            )

        QMessageBox.information(self, "Sucesso", "Presenças registradas com sucesso!")

    def atualizar(self):
        """Atualiza a view quando selecionada."""
        self._carregar_escalas()
