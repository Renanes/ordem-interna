from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QComboBox, QLabel, QMessageBox, QGroupBox, QFileDialog,
    QSpinBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor

from datetime import date
from database.models import PresencaModel, EscalaModel
from services.export_service import ExportService


class RelatoriosView(QWidget):
    """View para relatórios e estatísticas."""

    def __init__(self):
        super().__init__()
        self._setup_ui()

    def _setup_ui(self):
        """Configura a interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # Cabeçalho
        header_layout = QHBoxLayout()

        titulo = QLabel("Relatórios e Estatísticas")
        titulo.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        header_layout.addWidget(titulo)

        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Filtros
        filtro_group = QGroupBox("Período")
        filtro_layout = QHBoxLayout(filtro_group)

        filtro_layout.addWidget(QLabel("Mês:"))
        self.spin_mes = QSpinBox()
        self.spin_mes.setRange(1, 12)
        self.spin_mes.setValue(date.today().month)
        filtro_layout.addWidget(self.spin_mes)

        filtro_layout.addWidget(QLabel("Ano:"))
        self.spin_ano = QSpinBox()
        self.spin_ano.setRange(2020, 2100)
        self.spin_ano.setValue(date.today().year)
        filtro_layout.addWidget(self.spin_ano)

        btn_gerar = QPushButton("Gerar Relatório")
        btn_gerar.setStyleSheet("""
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
        btn_gerar.clicked.connect(self._gerar_relatorio)
        filtro_layout.addWidget(btn_gerar)

        filtro_layout.addStretch()

        # Resumo
        self.resumo_label = QLabel("")
        self.resumo_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        filtro_layout.addWidget(self.resumo_label)

        layout.addWidget(filtro_group)

        # Tabela de estatísticas
        stats_group = QGroupBox("Estatísticas por Voluntário")
        stats_layout = QVBoxLayout(stats_group)

        self.tabela = QTableWidget()
        self.tabela.setColumnCount(6)
        self.tabela.setHorizontalHeaderLabels([
            "Voluntário", "Categoria", "Escalas", "Presenças", "Faltas", "% Presença"
        ])
        self.tabela.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tabela.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setAlternatingRowColors(True)
        self.tabela.setSortingEnabled(True)
        stats_layout.addWidget(self.tabela)

        layout.addWidget(stats_group)

        # Botões de exportação
        btn_layout = QHBoxLayout()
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

    def _gerar_relatorio(self):
        """Gera o relatório de estatísticas."""
        mes = self.spin_mes.value()
        ano = self.spin_ano.value()

        stats = PresencaModel.estatisticas_por_voluntario(mes, ano)

        self.tabela.setRowCount(len(stats))
        self.stats_data = stats

        total_escalas = 0
        total_presencas = 0

        for row, stat in enumerate(stats):
            self.tabela.setItem(row, 0, QTableWidgetItem(stat['nome']))
            self.tabela.setItem(row, 1, QTableWidgetItem(stat['categoria']))

            escalas_item = QTableWidgetItem(str(stat['total_escalas']))
            escalas_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tabela.setItem(row, 2, escalas_item)

            presencas_item = QTableWidgetItem(str(stat['total_presencas']))
            presencas_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tabela.setItem(row, 3, presencas_item)

            faltas_item = QTableWidgetItem(str(stat['total_faltas']))
            faltas_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if stat['total_faltas'] > 0:
                faltas_item.setForeground(QColor("#e74c3c"))
            self.tabela.setItem(row, 4, faltas_item)

            percentual_item = QTableWidgetItem(f"{stat['percentual_presenca']}%")
            percentual_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if stat['percentual_presenca'] >= 90:
                percentual_item.setForeground(QColor("#27ae60"))
            elif stat['percentual_presenca'] < 70:
                percentual_item.setForeground(QColor("#e74c3c"))
            self.tabela.setItem(row, 5, percentual_item)

            total_escalas += stat['total_escalas']
            total_presencas += stat['total_presencas']

        # Resumo
        meses = ["", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
                 "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
        self.resumo_label.setText(
            f"Período: {meses[mes]}/{ano} | "
            f"Total de escalas: {total_escalas} | "
            f"Total de presenças: {total_presencas}"
        )

    def _exportar_csv(self):
        """Exporta o relatório para CSV."""
        if not hasattr(self, 'stats_data') or not self.stats_data:
            QMessageBox.warning(self, "Aviso", "Gere um relatório primeiro.")
            return

        mes = self.spin_mes.value()
        ano = self.spin_ano.value()

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Salvar CSV",
            f"relatorio_{mes:02d}_{ano}.csv",
            "CSV Files (*.csv)"
        )

        if filepath:
            ExportService.exportar_relatorio_csv(self.stats_data, filepath, mes, ano)
            QMessageBox.information(self, "Sucesso", f"Arquivo salvo em:\n{filepath}")

    def _exportar_pdf(self):
        """Exporta o relatório para PDF."""
        if not hasattr(self, 'stats_data') or not self.stats_data:
            QMessageBox.warning(self, "Aviso", "Gere um relatório primeiro.")
            return

        mes = self.spin_mes.value()
        ano = self.spin_ano.value()

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Salvar PDF",
            f"relatorio_{mes:02d}_{ano}.pdf",
            "PDF Files (*.pdf)"
        )

        if filepath:
            ExportService.exportar_relatorio_pdf(self.stats_data, filepath, mes, ano)
            QMessageBox.information(self, "Sucesso", f"Arquivo salvo em:\n{filepath}")

    def atualizar(self):
        """Atualiza a view quando selecionada."""
        self._gerar_relatorio()
