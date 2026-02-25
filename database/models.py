import json
from datetime import datetime, date
from .connection import get_connection


class VoluntarioModel:
    """Operações CRUD para voluntários."""

    @staticmethod
    def listar(apenas_ativos=True, categoria=None):
        """Lista todos os voluntários."""
        conn = get_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM voluntarios"
        params = []
        conditions = []

        if apenas_ativos:
            conditions.append("ativo = 1")
        if categoria:
            conditions.append("categoria = ?")
            params.append(categoria)

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY nome"
        cursor.execute(query, params)
        result = cursor.fetchall()
        conn.close()
        return [dict(row) for row in result]

    @staticmethod
    def buscar_por_id(voluntario_id):
        """Busca um voluntário pelo ID."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM voluntarios WHERE id = ?", (voluntario_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None

    @staticmethod
    def criar(nome, telefone, email, categoria, sexo):
        """Cria um novo voluntário."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO voluntarios (nome, telefone, email, categoria, sexo) VALUES (?, ?, ?, ?, ?)",
            (nome, telefone, email, categoria, sexo)
        )
        conn.commit()
        voluntario_id = cursor.lastrowid
        conn.close()
        return voluntario_id

    @staticmethod
    def atualizar(voluntario_id, nome, telefone, email, categoria, sexo):
        """Atualiza um voluntário existente."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE voluntarios SET nome=?, telefone=?, email=?, categoria=?, sexo=? WHERE id=?",
            (nome, telefone, email, categoria, sexo, voluntario_id)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def desativar(voluntario_id):
        """Desativa um voluntário (soft delete)."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE voluntarios SET ativo=0 WHERE id=?", (voluntario_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def ativar(voluntario_id):
        """Reativa um voluntário."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE voluntarios SET ativo=1 WHERE id=?", (voluntario_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def listar_elegiveis(posicao_id):
        """Lista voluntários elegíveis para uma posição específica."""
        conn = get_connection()
        cursor = conn.cursor()

        # Buscar requisitos da posição
        cursor.execute("SELECT categorias_permitidas, apenas_masculino FROM posicoes WHERE id = ?", (posicao_id,))
        posicao = cursor.fetchone()

        if not posicao:
            conn.close()
            return []

        categorias = json.loads(posicao['categorias_permitidas'])
        apenas_masculino = posicao['apenas_masculino']

        # Construir query
        placeholders = ','.join(['?' for _ in categorias])
        query = f"SELECT * FROM voluntarios WHERE ativo = 1 AND categoria IN ({placeholders})"
        params = categorias

        if apenas_masculino:
            query += " AND sexo = 'M'"

        query += " ORDER BY nome"
        cursor.execute(query, params)
        result = cursor.fetchall()
        conn.close()
        return [dict(row) for row in result]


class PosicaoModel:
    """Operações para posições."""

    @staticmethod
    def listar():
        """Lista todas as posições ordenadas."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM posicoes ORDER BY ordem")
        result = cursor.fetchall()
        conn.close()
        return [dict(row) for row in result]

    @staticmethod
    def buscar_por_id(posicao_id):
        """Busca uma posição pelo ID."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM posicoes WHERE id = ?", (posicao_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None


class EscalaModel:
    """Operações CRUD para escalas."""

    @staticmethod
    def listar(mes=None, ano=None):
        """Lista escalas, opcionalmente filtradas por mês/ano."""
        conn = get_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM escalas"
        params = []

        if mes and ano:
            query += " WHERE strftime('%m', data) = ? AND strftime('%Y', data) = ?"
            params = [f"{mes:02d}", str(ano)]

        query += " ORDER BY data DESC"
        cursor.execute(query, params)
        result = cursor.fetchall()
        conn.close()
        return [dict(row) for row in result]

    @staticmethod
    def buscar_por_data(data):
        """Busca uma escala pela data."""
        conn = get_connection()
        cursor = conn.cursor()
        if isinstance(data, date):
            data = data.isoformat()
        cursor.execute("SELECT * FROM escalas WHERE data = ?", (data,))
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None

    @staticmethod
    def buscar_por_id(escala_id):
        """Busca uma escala pelo ID."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM escalas WHERE id = ?", (escala_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None

    @staticmethod
    def criar(data, descricao=""):
        """Cria uma nova escala."""
        conn = get_connection()
        cursor = conn.cursor()
        if isinstance(data, date):
            data = data.isoformat()
        cursor.execute(
            "INSERT INTO escalas (data, descricao) VALUES (?, ?)",
            (data, descricao)
        )
        conn.commit()
        escala_id = cursor.lastrowid
        conn.close()
        return escala_id

    @staticmethod
    def excluir(escala_id):
        """Exclui uma escala e seus relacionamentos."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM escalas WHERE id = ?", (escala_id,))
        conn.commit()
        conn.close()


class EscalaVoluntarioModel:
    """Operações para associações escala-voluntário."""

    @staticmethod
    def listar_por_escala(escala_id):
        """Lista todas as atribuições de uma escala."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ev.*, v.nome as voluntario_nome, p.nome as posicao_nome
            FROM escala_voluntarios ev
            JOIN voluntarios v ON ev.voluntario_id = v.id
            JOIN posicoes p ON ev.posicao_id = p.id
            WHERE ev.escala_id = ?
            ORDER BY p.ordem
        ''', (escala_id,))
        result = cursor.fetchall()
        conn.close()
        return [dict(row) for row in result]

    @staticmethod
    def atribuir(escala_id, posicao_id, voluntario_id):
        """Atribui um voluntário a uma posição em uma escala."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            # Remover atribuição anterior para esta posição, se existir
            cursor.execute(
                "DELETE FROM escala_voluntarios WHERE escala_id = ? AND posicao_id = ?",
                (escala_id, posicao_id)
            )
            # Inserir nova atribuição
            if voluntario_id:
                cursor.execute(
                    "INSERT INTO escala_voluntarios (escala_id, posicao_id, voluntario_id) VALUES (?, ?, ?)",
                    (escala_id, posicao_id, voluntario_id)
                )
            conn.commit()
            conn.close()
            return True, ""
        except Exception as e:
            conn.rollback()
            conn.close()
            if "UNIQUE constraint failed: escala_voluntarios.escala_id, escala_voluntarios.voluntario_id" in str(e):
                return False, "Este voluntário já está escalado para outra posição nesta data."
            return False, str(e)

    @staticmethod
    def remover(escala_id, posicao_id):
        """Remove a atribuição de uma posição."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM escala_voluntarios WHERE escala_id = ? AND posicao_id = ?",
            (escala_id, posicao_id)
        )
        conn.commit()
        conn.close()

    @staticmethod
    def buscar_voluntario_escalado(escala_id, posicao_id):
        """Busca o voluntário escalado para uma posição específica."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT voluntario_id FROM escala_voluntarios WHERE escala_id = ? AND posicao_id = ?",
            (escala_id, posicao_id)
        )
        result = cursor.fetchone()
        conn.close()
        return result['voluntario_id'] if result else None


class PresencaModel:
    """Operações para registro de presenças."""

    @staticmethod
    def listar_por_escala(escala_id):
        """Lista presenças de uma escala."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.*, v.nome as voluntario_nome
            FROM presencas p
            JOIN voluntarios v ON p.voluntario_id = v.id
            WHERE p.escala_id = ?
        ''', (escala_id,))
        result = cursor.fetchall()
        conn.close()
        return [dict(row) for row in result]

    @staticmethod
    def registrar(escala_id, voluntario_id, presente, justificativa=""):
        """Registra ou atualiza a presença de um voluntário."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO presencas (escala_id, voluntario_id, presente, justificativa)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(escala_id, voluntario_id)
            DO UPDATE SET presente=excluded.presente, justificativa=excluded.justificativa
        ''', (escala_id, voluntario_id, 1 if presente else 0, justificativa))
        conn.commit()
        conn.close()

    @staticmethod
    def buscar_presenca(escala_id, voluntario_id):
        """Busca a presença de um voluntário em uma escala."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM presencas WHERE escala_id = ? AND voluntario_id = ?",
            (escala_id, voluntario_id)
        )
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None

    @staticmethod
    def estatisticas_por_voluntario(mes=None, ano=None):
        """Calcula estatísticas de presença por voluntário."""
        conn = get_connection()
        cursor = conn.cursor()

        query = '''
            SELECT
                v.id,
                v.nome,
                v.categoria,
                COUNT(DISTINCT ev.escala_id) as total_escalas,
                SUM(CASE WHEN p.presente = 1 THEN 1 ELSE 0 END) as total_presencas,
                SUM(CASE WHEN p.presente = 0 THEN 1 ELSE 0 END) as total_faltas
            FROM voluntarios v
            LEFT JOIN escala_voluntarios ev ON v.id = ev.voluntario_id
            LEFT JOIN escalas e ON ev.escala_id = e.id
            LEFT JOIN presencas p ON ev.escala_id = p.escala_id AND ev.voluntario_id = p.voluntario_id
            WHERE v.ativo = 1
        '''
        params = []

        if mes and ano:
            query += " AND strftime('%m', e.data) = ? AND strftime('%Y', e.data) = ?"
            params = [f"{mes:02d}", str(ano)]

        query += '''
            GROUP BY v.id, v.nome, v.categoria
            HAVING total_escalas > 0
            ORDER BY v.nome
        '''

        cursor.execute(query, params)
        result = cursor.fetchall()
        conn.close()

        # Calcular porcentagem
        stats = []
        for row in result:
            r = dict(row)
            r['total_presencas'] = r['total_presencas'] or 0
            r['total_faltas'] = r['total_faltas'] or 0
            if r['total_escalas'] > 0:
                r['percentual_presenca'] = round((r['total_presencas'] / r['total_escalas']) * 100, 1)
            else:
                r['percentual_presenca'] = 0
            stats.append(r)

        return stats
