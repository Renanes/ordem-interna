import sqlite3
import os
from pathlib import Path

DB_NAME = "escalas.db"

def get_db_path():
    """Retorna o caminho do banco de dados no diretório da aplicação."""
    app_dir = Path(__file__).parent.parent
    return app_dir / DB_NAME

def get_connection():
    """Retorna uma conexão com o banco de dados."""
    db_path = get_db_path()
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_database():
    """Inicializa o banco de dados criando as tabelas necessárias."""
    conn = get_connection()
    cursor = conn.cursor()

    # Tabela de voluntários
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS voluntarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            email TEXT,
            categoria TEXT NOT NULL,
            sexo TEXT CHECK(sexo IN ('M', 'F')),
            ativo INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Tabela de posições
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS posicoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            descricao TEXT,
            categorias_permitidas TEXT,
            apenas_masculino INTEGER DEFAULT 0,
            ordem INTEGER DEFAULT 0
        )
    ''')

    # Tabela de escalas (eventos/cultos)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS escalas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data DATE NOT NULL UNIQUE,
            descricao TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Tabela de associação escala-voluntário-posição
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS escala_voluntarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            escala_id INTEGER NOT NULL,
            posicao_id INTEGER NOT NULL,
            voluntario_id INTEGER NOT NULL,
            FOREIGN KEY (escala_id) REFERENCES escalas(id) ON DELETE CASCADE,
            FOREIGN KEY (posicao_id) REFERENCES posicoes(id),
            FOREIGN KEY (voluntario_id) REFERENCES voluntarios(id),
            UNIQUE(escala_id, posicao_id),
            UNIQUE(escala_id, voluntario_id)
        )
    ''')

    # Tabela de presenças
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS presencas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            escala_id INTEGER NOT NULL,
            voluntario_id INTEGER NOT NULL,
            presente INTEGER DEFAULT 0,
            justificativa TEXT,
            FOREIGN KEY (escala_id) REFERENCES escalas(id) ON DELETE CASCADE,
            FOREIGN KEY (voluntario_id) REFERENCES voluntarios(id),
            UNIQUE(escala_id, voluntario_id)
        )
    ''')

    conn.commit()

    # Inserir posições padrão se não existirem
    cursor.execute("SELECT COUNT(*) FROM posicoes")
    if cursor.fetchone()[0] == 0:
        posicoes_padrao = [
            ("Supervisor (Balcão 1/Móvel)", "Responsável pela supervisão geral", '["Obreiro", "Missionária", "Diácono"]', 0, 1),
            ("Oferta (Balcão 1)", "Responsável pela coleta de ofertas no balcão 1", '["Diácono", "Obreiro"]', 0, 2),
            ("Oferta (Balcão 2)", "Responsável pela coleta de ofertas no balcão 2", '["Obreiro", "Voluntário"]', 0, 3),
            ("Oferta (Balcão 2) - Auxiliar", "Auxiliar no balcão 2", '["Cooperador", "Voluntário"]', 0, 4),
            ("Auxiliar no Altar 1", "Voluntário posicionado no altar (lado 1)", '["Cooperador", "Voluntário"]', 1, 5),
            ("Auxiliar no Altar 2 (Púlpito)", "Voluntário no altar, próximo ao púlpito", '["Cooperador", "Voluntário"]', 1, 6),
            ("Centro 3", "Voluntário posicionado ao centro da igreja", '["Cooperador", "Voluntário"]', 0, 7),
            ("Centro 4", "Voluntário posicionado ao centro da igreja", '["Cooperador", "Voluntário"]', 0, 8),
        ]
        cursor.executemany(
            "INSERT INTO posicoes (nome, descricao, categorias_permitidas, apenas_masculino, ordem) VALUES (?, ?, ?, ?, ?)",
            posicoes_padrao
        )
        conn.commit()

    conn.close()

def seed_dados_exemplo():
    """Insere dados de exemplo para teste."""
    conn = get_connection()
    cursor = conn.cursor()

    # Verificar se já existem voluntários
    cursor.execute("SELECT COUNT(*) FROM voluntarios")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    voluntarios_exemplo = [
        ("João Silva", "(11) 99999-1111", "joao@email.com", "Diácono", "M"),
        ("Maria Santos", "(11) 99999-2222", "maria@email.com", "Missionária", "F"),
        ("Pedro Oliveira", "(11) 99999-3333", "pedro@email.com", "Obreiro", "M"),
        ("Ana Costa", "(11) 99999-4444", "ana@email.com", "Obreiro", "F"),
        ("Lucas Ferreira", "(11) 99999-5555", "lucas@email.com", "Cooperador", "M"),
        ("Carla Souza", "(11) 99999-6666", "carla@email.com", "Cooperador", "F"),
        ("Paulo Mendes", "(11) 99999-7777", "paulo@email.com", "Voluntário", "M"),
        ("Juliana Lima", "(11) 99999-8888", "juliana@email.com", "Voluntário", "F"),
        ("Roberto Alves", "(11) 99999-9999", "roberto@email.com", "Diácono", "M"),
        ("Fernanda Rocha", "(11) 99999-0000", "fernanda@email.com", "Cooperador", "F"),
        ("Marcos Pereira", "(11) 98888-1111", "marcos@email.com", "Voluntário", "M"),
        ("Patrícia Gomes", "(11) 98888-2222", "patricia@email.com", "Voluntário", "F"),
    ]

    cursor.executemany(
        "INSERT INTO voluntarios (nome, telefone, email, categoria, sexo) VALUES (?, ?, ?, ?, ?)",
        voluntarios_exemplo
    )
    conn.commit()
    conn.close()
