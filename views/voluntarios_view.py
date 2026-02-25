from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QFormLayout, QLineEdit, QComboBox, QLabel, QMessageBox,
    QFrame, QCheckBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from database.models import VoluntarioModel

CATEGORIAS = ["Diácono", "Missionária", "Obreiro", "Cooperador", "Voluntário"]


class VoluntarioDialog(QDialog):
    """Dialog para adicionar/editar voluntário."""

    def __init__(self, parent=None, voluntario=None):
        super().__init__(parent)
        self.voluntario = voluntario
        self.setWindowTitle("Editar Voluntário" if voluntario else "Novo Voluntário")
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)

        # Formulário
        form = QFormLayout()

        self.nome_input = QLineEdit()
        self.nome_input.setPlaceholderText("Nome completo")
        form.addRow("Nome:", self.nome_input)

        self.telefone_input = QLineEdit()
        self.telefone_input.setPlaceholderText("(XX) XXXXX-XXXX")
        form.addRow("Telefone:", self.telefone_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("email@exemplo.com")
        form.addRow("E-mail:", self.email_input)

        self.categoria_combo = QComboBox()
        self.categoria_combo.addItems(CATEGORIAS)
        form.addRow("Categoria:", self.categoria_combo)

        self.sexo_combo = QComboBox()
        self.sexo_combo.addItems(["Masculino", "Feminino"])
        form.addRow("Sexo:", self.sexo_combo)

        layout.addLayout(form)

        # Preencher dados se for edição
        if voluntario:
            self.nome_input.setText(voluntario['nome'])
            self.telefone_input.setText(voluntario['telefone'] or "")
            self.email_input.setText(voluntario['email'] or "")
            if voluntario['categoria'] in CATEGORIAS:
                self.categoria_combo.setCurrentText(voluntario['categoria'])
            if voluntario['sexo'] == 'M':
                self.sexo_combo.setCurrentIndex(0)
            else:
                self.sexo_combo.setCurrentIndex(1)

        # Botões
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        btn_cancelar = QPushButton("Cancelar")
        btn_cancelar.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancelar)

        btn_salvar = QPushButton("Salvar")
        btn_salvar.setStyleSheet("background-color: #3498db; color: white;")
        btn_salvar.clicked.connect(self._salvar)
        btn_layout.addWidget(btn_salvar)

        layout.addLayout(btn_layout)

    def _salvar(self):
        """Valida e salva o voluntário."""
        nome = self.nome_input.text().strip()
        if not nome:
            QMessageBox.warning(self, "Erro", "O nome é obrigatório.")
            return

        self.dados = {
            'nome': nome,
            'telefone': self.telefone_input.text().strip(),
            'email': self.email_input.text().strip(),
            'categoria': self.categoria_combo.currentText(),
            'sexo': 'M' if self.sexo_combo.currentIndex() == 0 else 'F'
        }
        self.accept()


class VoluntariosView(QWidget):
    """View para gerenciamento de voluntários."""

    def __init__(self):
        super().__init__()
        self._setup_ui()
        self._carregar_dados()

    def _setup_ui(self):
        """Configura a interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Cabeçalho
        header_layout = QHBoxLayout()

        titulo = QLabel("Voluntários")
        titulo.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        header_layout.addWidget(titulo)

        header_layout.addStretch()

        # Filtros
        self.filtro_categoria = QComboBox()
        self.filtro_categoria.addItem("Todas as categorias")
        self.filtro_categoria.addItems(CATEGORIAS)
        self.filtro_categoria.currentIndexChanged.connect(self._carregar_dados)
        header_layout.addWidget(self.filtro_categoria)

        self.mostrar_inativos = QCheckBox("Mostrar inativos")
        self.mostrar_inativos.stateChanged.connect(self._carregar_dados)
        header_layout.addWidget(self.mostrar_inativos)

        btn_novo = QPushButton("+ Novo Voluntário")
        btn_novo.setStyleSheet("""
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
        btn_novo.clicked.connect(self._novo_voluntario)
        header_layout.addWidget(btn_novo)

        layout.addLayout(header_layout)

        # Tabela
        self.tabela = QTableWidget()
        self.tabela.setColumnCount(6)
        self.tabela.setHorizontalHeaderLabels(["Nome", "Telefone", "E-mail", "Categoria", "Sexo", "Status"])
        self.tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.tabela.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setAlternatingRowColors(True)
        self.tabela.doubleClicked.connect(self._editar_voluntario)
        layout.addWidget(self.tabela)

        # Botões de ação
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.btn_editar = QPushButton("Editar")
        self.btn_editar.clicked.connect(self._editar_voluntario)
        btn_layout.addWidget(self.btn_editar)

        self.btn_desativar = QPushButton("Desativar")
        self.btn_desativar.setStyleSheet("background-color: #e74c3c; color: white;")
        self.btn_desativar.clicked.connect(self._alternar_status)
        btn_layout.addWidget(self.btn_desativar)

        layout.addLayout(btn_layout)

    def _carregar_dados(self):
        """Carrega os voluntários na tabela."""
        categoria = None
        if self.filtro_categoria.currentIndex() > 0:
            categoria = self.filtro_categoria.currentText()

        apenas_ativos = not self.mostrar_inativos.isChecked()
        voluntarios = VoluntarioModel.listar(apenas_ativos=apenas_ativos, categoria=categoria)

        self.tabela.setRowCount(len(voluntarios))
        self.voluntarios_data = voluntarios

        for row, vol in enumerate(voluntarios):
            self.tabela.setItem(row, 0, QTableWidgetItem(vol['nome']))
            self.tabela.setItem(row, 1, QTableWidgetItem(vol['telefone'] or ""))
            self.tabela.setItem(row, 2, QTableWidgetItem(vol['email'] or ""))
            self.tabela.setItem(row, 3, QTableWidgetItem(vol['categoria']))
            sexo_texto = "Masculino" if vol['sexo'] == 'M' else "Feminino"
            self.tabela.setItem(row, 4, QTableWidgetItem(sexo_texto))
            status = "Ativo" if vol['ativo'] else "Inativo"
            status_item = QTableWidgetItem(status)
            if not vol['ativo']:
                status_item.setForeground(Qt.GlobalColor.red)
            self.tabela.setItem(row, 5, status_item)

    def _novo_voluntario(self):
        """Abre o dialog para criar novo voluntário."""
        dialog = VoluntarioDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            dados = dialog.dados
            VoluntarioModel.criar(
                dados['nome'],
                dados['telefone'],
                dados['email'],
                dados['categoria'],
                dados['sexo']
            )
            self._carregar_dados()
            QMessageBox.information(self, "Sucesso", "Voluntário cadastrado com sucesso!")

    def _editar_voluntario(self):
        """Abre o dialog para editar voluntário selecionado."""
        row = self.tabela.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um voluntário para editar.")
            return

        voluntario = self.voluntarios_data[row]
        dialog = VoluntarioDialog(self, voluntario)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            dados = dialog.dados
            VoluntarioModel.atualizar(
                voluntario['id'],
                dados['nome'],
                dados['telefone'],
                dados['email'],
                dados['categoria'],
                dados['sexo']
            )
            self._carregar_dados()
            QMessageBox.information(self, "Sucesso", "Voluntário atualizado com sucesso!")

    def _alternar_status(self):
        """Ativa ou desativa o voluntário selecionado."""
        row = self.tabela.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Aviso", "Selecione um voluntário.")
            return

        voluntario = self.voluntarios_data[row]

        if voluntario['ativo']:
            resposta = QMessageBox.question(
                self, "Confirmar",
                f"Deseja desativar o voluntário '{voluntario['nome']}'?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if resposta == QMessageBox.StandardButton.Yes:
                VoluntarioModel.desativar(voluntario['id'])
                self._carregar_dados()
        else:
            resposta = QMessageBox.question(
                self, "Confirmar",
                f"Deseja reativar o voluntário '{voluntario['nome']}'?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if resposta == QMessageBox.StandardButton.Yes:
                VoluntarioModel.ativar(voluntario['id'])
                self._carregar_dados()

    def atualizar(self):
        """Atualiza a view quando selecionada."""
        self._carregar_dados()
