from asyncio import exceptions
from asyncio import exceptions
from fastapi import datastructures
import os
import sqlite3
from utilidades import formatar_cpf_cnpj


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Define onde o banco de dados será gerado:
PROJECT_ROOT = os.path.dirname(BASE_DIR)
DB_PATH = os.path.join(PROJECT_ROOT + "/Backend/rastreio.db")

# DB_PATH = os.path.join(BASE_DIR, "rastreio.db")


def inicializar_banco():
    # Conecta ao arquivo usando o caminho definido acima
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS AGROTOXICOS (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Lote TEXT NOT NULL,
            Status TEXT NOT NULL,
            Data_fabricação DATE NOT NULL,
            Data_validade DATE NOT NULL,
            fabricante int NOT NULL,
            posse_atual int NOT NULL,
            receita_id int,
            FOREIGN KEY (posse_atual) REFERENCES ENTIDADES(id),
            FOREIGN KEY (fabricante) REFERENCES ENTIDADES(id),
            FOREIGN KEY (receita_id) REFERENCES RECEITAS(id)
        );

        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS ENTIDADES (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Nome TEXT NOT NULL,
            CPFCNPJ TEXT NOT NULL,
            Tipo TEXT NOT NULL
        );
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS MOVIMENTAÇÕES (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Agrotoxico_id int NOT NULL,
            Entidade_origem int NOT NULL,
            Entidade_destino int NOT NULL,
            Data_hora datetime not null default current_timestamp,
            FOREIGN KEY (Agrotoxico_id) REFERENCES AGROTOXICOS(id),
            FOREIGN KEY (Entidade_origem) REFERENCES ENTIDADES(id),
            FOREIGN KEY (Entidade_destino) REFERENCES ENTIDADES(id)
        );
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS PROFISSIONAIS (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Nome TEXT NOT NULL,
            CPF TEXT NOT NULL,
            CNPJ_empresa TEXT,
            CREDENCIAL TEXT
        );
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS RECEITAS (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_profissional int NOT NULL,
            data date not null,
            FOREIGN KEY (id_profissional) REFERENCES PROFISSIONAIS(id)
        );
        """
    )

    conn.commit()
    conn.close()


# AGROTOXICOS
def adicionar_agrotoxico(Lote: str, Status: str, Data_fabricação: str, Data_validade: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO AGROTOXICOS (Lote, Status, Data_fabricação, Data_validade) VALUES (?, ?, ?, ?)",
            (Lote, Status, Data_fabricação, Data_validade)
        )
        novo_id = cursor.lastrowid
        conn.commit()
        return f"Agrotóxico criado com sucesso, id: {novo_id}"
    except Exception as e:
        return f"Erro ao adicionar agrotoxico: {e}"
    finally:
        conn.close()

def atualizar_agrotoxico(id: int, Lote: str, Status: str, Data_fabricação: str, Data_validade: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE AGROTOXICOS SET Lote = ?, Status = ?, Data_fabricação = ?, Data_validade = ? WHERE id = ?",
            (Lote, Status, Data_fabricação, Data_validade, id)
        )
        conn.commit()
        return f"Agrotóxico atualizado com sucesso"
    except Exception as e:
        return f"Erro ao atualizar agrotóxico: {e}"
    finally:
        conn.close()

def buscar_agrotoxico_id(id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, Lote, Status, Data_fabricação, Data_validade FROM AGROTOXICOS WHERE id = ?",
            (id,)
        )
        linha = cursor.fetchone()
        if linha:
            return {
                "id": linha[0],
                "Lote": linha[1],
                "Status": linha[2],
                "Data_fabricação": linha[3],
                "Data_validade": linha[4]
            }
        return None
    except Exception as e:
        return f"Erro ao buscar agrotóxico: {e}"
    finally:
        conn.close()

def deletar_agrotoxico(id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "DELETE FROM AGROTOXICOS WHERE id = ?",
            (id,)
        )
        conn.commit()
        return "Agrotóxico deletado com sucesso"
    except Exception as e:
        return f"Erro ao deletar agrotóxico: {e}"
    finally:
        conn.close()
 


#ENTIDADES
def adicionar_entidade(Nome: str, CPFCNPJ: str, Tipo: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if Tipo != "FABRICANTE" and Tipo != "DISTRIBUIDOR" and Tipo != "PRODUTOR":
        return "Tipo de entidade inválido"
    elif len(CPFCNPJ) not in (11, 14) or not CPFCNPJ.isdigit():
        return "CPF ou CNPJ inválido"
    else:
        try:
            cursor.execute(
                "INSERT INTO ENTIDADES (Nome, CPFCNPJ, Tipo) VALUES (?, ?, ?)",
                (Nome, CPFCNPJ, Tipo)
            )
            conn.commit()
            return "Entidade adicionada com sucesso"
        except Exception as e:
            return f"Erro ao adicionar entidade: {e}"
        finally:
            conn.close()


def buscar_entidade_id(id: int):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, Nome, CPFCNPJ, Tipo FROM ENTIDADES WHERE id = ?",
            (id,)
        )
        linha = cursor.fetchone()
        if linha:
            return {
                "id": linha[0],
                "Nome": linha[1],
                "CPFCNPJ": formatar_cpf_cnpj(linha[2]),
                "Tipo": linha[3]
            }
        return None
    except Exception as e:
        return f"Erro ao buscar entidade: {e}"
    finally:
        conn.close()

def atualizar_entidade(id: int, Nome: str, CPFCNPJ: str, Tipo: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    CPFCNPJ_limpo = "".join(c for c in CPFCNPJ if c.isdigit())
    
    if Tipo != "FABRICANTE" and Tipo != "DISTRIBUIDOR" and Tipo != "PRODUTOR":
        return "Tipo de entidade inválido"
    elif len(CPFCNPJ_limpo) not in (11, 14):
        return "CPF ou CNPJ inválido"
    else:
        try:
            cursor.execute(
                "UPDATE ENTIDADES SET Nome = ?, CPFCNPJ = ?, Tipo = ? WHERE id = ?",
                (Nome, CPFCNPJ_limpo, Tipo, id)
            )
            conn.commit()
            return f"Entidade atualizada com sucesso"
        except Exception as e:
            return f"Erro ao atualizar entidade: {e}"
        finally:
            conn.close()


# ==========================================
# BUSCA UNIVERSAL
# ==========================================
def buscar_universal(tabela: str, campo: str, valor: str):
    """
    Busca genérica segura usando whitelists para evitar SQL Injection.
    """
    tabelas_permitidas = {
        "AGROTOXICOS": ["id", "Lote", "Status", "Data_fabricação", "Data_validade", "fabricante", "posse_atual", "receita_id"],
        "ENTIDADES": ["id", "Nome", "CPFCNPJ", "Tipo"],
        "PROFISSIONAIS": ["id", "Nome", "CPF", "CNPJ_empresa", "CREDENCIAL"],
        "RECEITAS": ["id", "id_profissional", "data"],
        "MOVIMENTAÇÕES": ["id", "Agrotoxico_id", "Entidade_origem", "Entidade_destino", "Data_hora"]
    }

    tabela = tabela.upper()
    if tabela not in tabelas_permitidas:
        return {"erro": "Tabela inválida ou não permitida"}
    
    campo_exato = None
    for c in tabelas_permitidas[tabela]:
        if c.lower() == campo.lower():
            campo_exato = c
            break
            
    if not campo_exato:
        return {"erro": f"Campo inválido para a tabela {tabela}"}

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        # Montagem segura: tabela e campo já passaram pela whitelist.
        query = f"SELECT * FROM {tabela} WHERE {campo_exato} LIKE ?"
        
        # Para ID, busca exata. Para o resto, LIKE com %%
        if campo_exato.lower() == "id" or campo_exato.lower().endswith("_id"):
            param = valor
        else:
            param = f"%{valor}%"
            
        cursor.execute(query, (param,))
        linhas = cursor.fetchall()
        
        return [dict(linha) for linha in linhas]
    except Exception as e:
        return {"erro": f"Erro na busca: {str(e)}"}
    finally:
        conn.close()

# ==========================================
# HISTÓRICO DE AGROTÓXICO (TIMELINE)
# ==========================================
def buscar_historico_agrotoxico(id_agrotoxico: int):
    """
    Busca o histórico de movimentações de um agrotóxico específico,
    fazendo JOIN com a tabela ENTIDADES para pegar os nomes reais.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        query = """
            SELECT 
                M.id as movimentacao_id,
                M.Data_hora,
                EO.Nome as Origem,
                EO.Tipo as Tipo_Origem,
                ED.Nome as Destino,
                ED.Tipo as Tipo_Destino
            FROM MOVIMENTAÇÕES M
            LEFT JOIN ENTIDADES EO ON M.Entidade_origem = EO.id
            LEFT JOIN ENTIDADES ED ON M.Entidade_destino = ED.id
            WHERE M.Agrotoxico_id = ?
            ORDER BY M.Data_hora ASC
        """
        cursor.execute(query, (id_agrotoxico,))
        linhas = cursor.fetchall()
        
        return [dict(linha) for linha in linhas]
    except Exception as e:
        return {"erro": f"Erro ao buscar histórico: {str(e)}"}
    finally:
        conn.close()
