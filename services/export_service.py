import csv
from datetime import date
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER

from database.models import EscalaModel, EscalaVoluntarioModel, PosicaoModel

NOME_IGREJA = "Igreja Sara Ilha"
MINISTERIO = "Ministério de Ordem Interna"


class ExportService:
    """Serviço de exportação de dados para CSV e PDF."""

    @staticmethod
    def exportar_escala_csv(escala_id, filepath):
        """Exporta uma escala para CSV."""
        escala = EscalaModel.buscar_por_id(escala_id)
        atribuicoes = EscalaVoluntarioModel.listar_por_escala(escala_id)

        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)

            # Cabeçalho
            writer.writerow([NOME_IGREJA])
            writer.writerow([MINISTERIO])
            writer.writerow([])

            data_formatada = date.fromisoformat(escala['data']).strftime('%d/%m/%Y')
            writer.writerow([f"Escala do dia: {data_formatada}"])
            writer.writerow([])

            # Tabela
            writer.writerow(["Posição", "Voluntário"])
            for atrib in atribuicoes:
                writer.writerow([atrib['posicao_nome'], atrib['voluntario_nome']])

    @staticmethod
    def exportar_escala_pdf(escala_id, filepath):
        """Exporta uma escala para PDF."""
        escala = EscalaModel.buscar_por_id(escala_id)
        atribuicoes = EscalaVoluntarioModel.listar_por_escala(escala_id)

        doc = SimpleDocTemplate(filepath, pagesize=A4,
                                rightMargin=2*cm, leftMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            alignment=TA_CENTER,
            spaceAfter=12
        )
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            alignment=TA_CENTER,
            fontSize=12,
            textColor=colors.grey,
            spaceAfter=20
        )

        elements = []

        # Cabeçalho
        elements.append(Paragraph(NOME_IGREJA, title_style))
        elements.append(Paragraph(MINISTERIO, subtitle_style))

        data_formatada = date.fromisoformat(escala['data']).strftime('%d/%m/%Y')
        elements.append(Paragraph(f"<b>Escala do dia: {data_formatada}</b>", styles['Heading2']))
        elements.append(Spacer(1, 20))

        # Tabela
        data = [["Posição", "Voluntário"]]
        for atrib in atribuicoes:
            data.append([atrib['posicao_nome'], atrib['voluntario_nome']])

        # Preencher posições vazias
        posicoes = PosicaoModel.listar()
        posicoes_preenchidas = {a['posicao_nome'] for a in atribuicoes}
        for pos in posicoes:
            if pos['nome'] not in posicoes_preenchidas:
                data.append([pos['nome'], "---"])

        table = Table(data, colWidths=[10*cm, 6*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dee2e6')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ]))

        elements.append(table)

        doc.build(elements)

    @staticmethod
    def exportar_mes_csv(mes, ano, filepath):
        """Exporta todas as escalas de um mês para CSV."""
        escalas = EscalaModel.listar(mes=mes, ano=ano)

        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)

            # Cabeçalho
            writer.writerow([NOME_IGREJA])
            writer.writerow([MINISTERIO])
            writer.writerow([])

            meses = ["", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
                     "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
            writer.writerow([f"Escalas de {meses[mes]} de {ano}"])
            writer.writerow([])

            posicoes = PosicaoModel.listar()
            header = ["Data"] + [p['nome'] for p in posicoes]
            writer.writerow(header)

            for escala in escalas:
                atribuicoes = EscalaVoluntarioModel.listar_por_escala(escala['id'])
                atrib_dict = {a['posicao_nome']: a['voluntario_nome'] for a in atribuicoes}

                data_formatada = date.fromisoformat(escala['data']).strftime('%d/%m/%Y')
                row = [data_formatada]
                for pos in posicoes:
                    row.append(atrib_dict.get(pos['nome'], "---"))
                writer.writerow(row)

    @staticmethod
    def exportar_mes_pdf(mes, ano, filepath):
        """Exporta todas as escalas de um mês para PDF."""
        escalas = EscalaModel.listar(mes=mes, ano=ano)

        doc = SimpleDocTemplate(filepath, pagesize=A4, leftMargin=1*cm, rightMargin=1*cm,
                                topMargin=2*cm, bottomMargin=2*cm)

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            alignment=TA_CENTER,
            spaceAfter=12
        )

        elements = []

        # Cabeçalho
        elements.append(Paragraph(NOME_IGREJA, title_style))

        meses = ["", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
                 "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
        elements.append(Paragraph(f"Escalas de {meses[mes]} de {ano}", styles['Heading2']))
        elements.append(Spacer(1, 20))

        posicoes = PosicaoModel.listar()

        # Criar tabela com todas as escalas
        header = ["Data"] + [p['nome'][:15] for p in posicoes]  # Truncar nomes longos
        data = [header]

        for escala in escalas:
            atribuicoes = EscalaVoluntarioModel.listar_por_escala(escala['id'])
            atrib_dict = {a['posicao_nome']: a['voluntario_nome'] for a in atribuicoes}

            data_formatada = date.fromisoformat(escala['data']).strftime('%d/%m')
            row = [data_formatada]
            for pos in posicoes:
                nome = atrib_dict.get(pos['nome'], "---")
                # Truncar nomes longos
                if len(nome) > 12:
                    nome = nome[:10] + "..."
                row.append(nome)
            data.append(row)

        col_widths = [1.5*cm] + [2*cm] * len(posicoes)
        table = Table(data, colWidths=col_widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 7),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ]))

        elements.append(table)
        doc.build(elements)

    @staticmethod
    def exportar_relatorio_csv(stats, filepath, mes, ano):
        """Exporta relatório de estatísticas para CSV."""
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)

            # Cabeçalho
            writer.writerow([NOME_IGREJA])
            writer.writerow([MINISTERIO])
            writer.writerow([])

            meses = ["", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
                     "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
            writer.writerow([f"Relatório de Presença - {meses[mes]} de {ano}"])
            writer.writerow([])

            # Tabela
            writer.writerow(["Voluntário", "Categoria", "Escalas", "Presenças", "Faltas", "% Presença"])
            for stat in stats:
                writer.writerow([
                    stat['nome'],
                    stat['categoria'],
                    stat['total_escalas'],
                    stat['total_presencas'],
                    stat['total_faltas'],
                    f"{stat['percentual_presenca']}%"
                ])

    @staticmethod
    def exportar_relatorio_pdf(stats, filepath, mes, ano):
        """Exporta relatório de estatísticas para PDF."""
        doc = SimpleDocTemplate(filepath, pagesize=A4,
                                rightMargin=2*cm, leftMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            alignment=TA_CENTER,
            spaceAfter=12
        )
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            alignment=TA_CENTER,
            fontSize=12,
            textColor=colors.grey,
            spaceAfter=20
        )

        elements = []

        # Cabeçalho
        elements.append(Paragraph(NOME_IGREJA, title_style))
        elements.append(Paragraph(MINISTERIO, subtitle_style))

        meses = ["", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
                 "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
        elements.append(Paragraph(f"<b>Relatório de Presença - {meses[mes]} de {ano}</b>", styles['Heading2']))
        elements.append(Spacer(1, 20))

        # Tabela
        data = [["Voluntário", "Categoria", "Escalas", "Presenças", "Faltas", "%"]]
        for stat in stats:
            data.append([
                stat['nome'],
                stat['categoria'],
                str(stat['total_escalas']),
                str(stat['total_presencas']),
                str(stat['total_faltas']),
                f"{stat['percentual_presenca']}%"
            ])

        table = Table(data, colWidths=[5*cm, 3*cm, 2*cm, 2.5*cm, 2*cm, 1.5*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (1, -1), 'LEFT'),
            ('ALIGN', (2, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dee2e6')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ]))

        elements.append(table)

        # Resumo
        elements.append(Spacer(1, 30))
        total_escalas = sum(s['total_escalas'] for s in stats)
        total_presencas = sum(s['total_presencas'] for s in stats)
        total_faltas = sum(s['total_faltas'] for s in stats)
        percentual_geral = round((total_presencas / total_escalas * 100), 1) if total_escalas > 0 else 0

        resumo = f"""
        <b>Resumo Geral:</b><br/>
        Total de escalas: {total_escalas}<br/>
        Total de presenças: {total_presencas}<br/>
        Total de faltas: {total_faltas}<br/>
        Percentual geral de presença: {percentual_geral}%
        """
        elements.append(Paragraph(resumo, styles['Normal']))

        doc.build(elements)
