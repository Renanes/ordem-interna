from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QFormLayout, QLineEdit, QComboBox, QLabel, QMessageBox,
    QFrame, QDateEdit, QGroupBox, QGridLayout, QFileDialog
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont

from datetime import date
from database.models import (
    VoluntarioModel, PosicaoModel, EscalaModel, EscalaVoluntarioModel
)
from services.export_service import ExportService


class EscalasView(QWidget):
    """View para montagem de escalas."""

    def __init__(self):
        super().__init__()
        self.escala_atual = None
        self.posicoes = PosicaoModel.listar()
        self.combos_voluntarios = {}
        self._setup_ui()

    def _setup_ui(self):
        """Configura a interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Cabeçalho
        header_layout = QHBoxLayout()

        titulo = QLabel("Montagem de Escalas")
        titulo.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        header_layout.addWidget(titulo)

        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Área de seleção de data
        data_group = QGroupBox("Selecionar Data")
        data_layout = QHBoxLayout(data_group)

        data_layout.addWidget(QLabel("Data:"))
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        data_layout.addWidget(self.date_edit)

        btn_carregar = QPushButton("Carregar/Criar Escala")
        btn_carregar.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 15px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        btn_carregar.clicked.connect(self._carregar_escala)
        data_layout.addWidget(btn_carregar)

        data_layout.addStretch()

        # Info da escala
        self.info_label = QLabel("")
        self.info_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        data_layout.addWidget(self.info_label)

        layout.addWidget(data_group)

        # Grid de posições
        self.posicoes_group = QGroupBox("Posições da Escala")
        posicoes_layout = QGridLayout(self.posicoes_group)

        for i, posicao in enumerate(self.posicoes):
            row = i // 2
            col = (i % 2) * 2

            label = QLabel(f"{posicao['nome']}:")
            label.setStyleSheet("font-weight: bold;")
            posicoes_layout.addWidget(label, row, col)

            combo = QComboBox()
            combo.setMinimumWidth(200)
            combo.currentIndexChanged.connect(
                lambda idx, p=posicao['id']: self._voluntario_selecionado(p)
            )
            posicoes_layout.addWidget(combo, row, col + 1)
            self.combos_voluntarios[posicao['id']] = combo

        layout.addWidget(self.posicoes_group)

        # Botões de ação
        btn_layout = QHBoxLayout()

        btn_salvar = QPushButton("Salvar Escala")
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
        btn_salvar.clicked.connect(self._salvar_escala)
        btn_layout.addWidget(btn_salvar)

        btn_layout.addStretch()

        btn_csv = QPushButton("Exportar CSV")
        btn_csv.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
        """)
        btn_csv.clicked.connect(self._exportar_csv)
        btn_layout.addWidget(btn_csv)

        btn_pdf = QPushButton("Exportar PDF")
        btn_pdf.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        btn_pdf.clicked.connect(self._exportar_pdf)
        btn_layout.addWidget(btn_pdf)

        layout.addLayout(btn_layout)

        # Lista de escalas do mês
        escalas_group = QGroupBox("Escalas Recentes")
        escalas_layout = QVBoxLayout(escalas_group)

        self.tabela_escalas = QTableWidget()
        self.tabela_escalas.setColumnCount(3)
        self.tabela_escalas.setHorizontalHeaderLabels(["Data", "Descrição", "Voluntários Escalados"])
        self.tabela_escalas.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela_escalas.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tabela_escalas.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela_escalas.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela_escalas.doubleClicked.connect(self._carregar_escala_selecionada)
        escalas_layout.addWidget(self.tabela_escalas)

        layout.addWidget(escalas_group)

        # Carregar escalas recentes
        self._carregar_lista_escalas()

    def _carregar_escala(self):
        """Carrega ou cria uma escala para a data selecionada."""
        qdate = self.date_edit.date()
        data = date(qdate.year(), qdate.month(), qdate.day())

        # Buscar escala existente ou criar nova
        escala = EscalaModel.buscar_por_data(data)
        if not escala:
            escala_id = EscalaModel.criar(data, f"Culto de {data.strftime('%d/%m/%Y')}")
            escala = EscalaModel.buscar_por_id(escala_id)
            self.info_label.setText("Nova escala criada")
        else:
            self.info_label.setText("Escala existente carregada")

        self.escala_atual = escala
        self._preencher_combos()
        self._carregar_lista_escalas()

    def _preencher_combos(self):
        """Preenche os combos com voluntários elegíveis."""
        if not self.escala_atual:
            return

        for posicao in self.posicoes:
            combo = self.combos_voluntarios[posicao['id']]
            combo.blockSignals(True)
            combo.clear()
            combo.addItem("-- Selecione --", None)

            # Buscar voluntários elegíveis
            elegiveis = VoluntarioModel.listar_elegiveis(posicao['id'])
            for vol in elegiveis:
                combo.addItem(vol['nome'], vol['id'])

            # Verificar se já há alguém escalado
            voluntario_id = EscalaVoluntarioModel.buscar_voluntario_escalado(
                self.escala_atual['id'], posicao['id']
            )
            if voluntario_id:
                index = combo.findData(voluntario_id)
                if index >= 0:
                    combo.setCurrentIndex(index)

            combo.blockSignals(False)

    def _voluntario_selecionado(self, posicao_id):
        """Chamado quando um voluntário é selecionado em um combo."""
        if not self.escala_atual:
            return

        combo = self.combos_voluntarios[posicao_id]
        voluntario_id = combo.currentData()

        if voluntario_id:
            sucesso, erro = EscalaVoluntarioModel.atribuir(
                self.escala_atual['id'], posicao_id, voluntario_id
            )
            if not sucesso:
                QMessageBox.warning(self, "Conflito", erro)
                # Reverter seleção
                combo.blockSignals(True)
                combo.setCurrentIndex(0)
                combo.blockSignals(False)
        else:
            EscalaVoluntarioModel.remover(self.escala_atual['id'], posicao_id)

    def _salvar_escala(self):
        """Salva a escala atual."""
        if not self.escala_atual:
            QMessageBox.warning(self, "Aviso", "Carregue ou crie uma escala primeiro.")
            return

        # As atribuições já são salvas automaticamente
        QMessageBox.information(self, "Sucesso", "Escala salva com sucesso!")
        self._carregar_lista_escalas()

    def _carregar_lista_escalas(self):
        """Carrega a lista de escalas recentes."""
        hoje = date.today()
        escalas = EscalaModel.listar(mes=hoje.month, ano=hoje.year)

        self.tabela_escalas.setRowCount(len(escalas))

        for row, escala in enumerate(escalas):
            data_formatada = date.fromisoformat(escala['data']).strftime('%d/%m/%Y')
            self.tabela_escalas.setItem(row, 0, QTableWidgetItem(data_formatada))
            self.tabela_escalas.setItem(row, 1, QTableWidgetItem(escala['descricao'] or ""))

            # Contar voluntários escalados
            atribuicoes = EscalaVoluntarioModel.listar_por_escala(escala['id'])
            self.tabela_escalas.setItem(row, 2, QTableWidgetItem(str(len(atribuicoes))))

        self.escalas_lista = escalas

    def _carregar_escala_selecionada(self):
        """Carrega a escala selecionada na tabela."""
        row = self.tabela_escalas.currentRow()
        if row < 0:
            return

        escala = self.escalas_lista[row]
        data = date.fromisoformat(escala['data'])
        self.date_edit.setDate(QDate(data.year, data.month, data.day))
        self.escala_atual = escala
        self.info_label.setText("Escala existente carregada")
        self._preencher_combos()

    def _exportar_csv(self):
        """Exporta a escala atual para CSV."""
        if not self.escala_atual:
            QMessageBox.warning(self, "Aviso", "Carregue uma escala primeiro.")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Salvar CSV",
            f"escala_{self.escala_atual['data']}.csv",
            "CSV Files (*.csv)"
        )

        if filepath:
            ExportService.exportar_escala_csv(self.escala_atual['id'], filepath)
            QMessageBox.information(self, "Sucesso", f"Arquivo salvo em:\n{filepath}")

    def _exportar_pdf(self):
        """Exporta a escala atual para PDF."""
        if not self.escala_atual:
            QMessageBox.warning(self, "Aviso", "Carregue uma escala primeiro.")
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Salvar PDF",
            f"escala_{self.escala_atual['data']}.pdf",
            "PDF Files (*.pdf)"
        )

        if filepath:
            ExportService.exportar_escala_pdf(self.escala_atual['id'], filepath)
            QMessageBox.information(self, "Sucesso", f"Arquivo salvo em:\n{filepath}")

    def atualizar(self):
        """Atualiza a view quando selecionada."""
        self.posicoes = PosicaoModel.listar()
        self._carregar_lista_escalas()
        if self.escala_atual:
            self._preencher_combos()
