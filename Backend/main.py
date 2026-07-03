from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import funcoes_database as db

db.inicializar_banco()

app = FastAPI()

# Configuração do CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permite qualquer origem (em desenvolvimento)
    allow_credentials=True,
    allow_methods=["*"], # Permite GET, POST, PUT, DELETE
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"BEM VINDO A API DE RASTREABILIDADE DE AGROTÓXICOS"}

@app.get("/agrotoxico/")
def read_agrotoxico(id: int):
    resultado = db.buscar_agrotoxico_id(id)
    if resultado is None:
        return {"erro": "Agrotóxico não encontrado"}
    return resultado

@app.post("/add_agrotoxico/")
def adicionar_agrotoxico_endpoint(lote: str, status: str, data_fabricacao: str, data_validade: str):
    return db.adicionar_agrotoxico(lote, status, data_fabricacao, data_validade)

@app.put("/att_agrotoxico")
def atualizar_agrotoxico_endpoint(id: int, lote: str = None, status: str = None, data_fabricacao: str = None, data_validade: str = None):
    if id is None:
        return {"erro": "ID não informado"}
    agrotoxico_antigo = db.buscar_agrotoxico_id(id)
    if agrotoxico_antigo is None:
        return {"erro": "Agrotóxico não encontrado"}
    if lote is not None:
        agrotoxico_antigo["Lote"] = lote
    if status is not None:
        agrotoxico_antigo["Status"] = status
    if data_fabricacao is not None:
        agrotoxico_antigo["Data_fabricação"] = data_fabricacao
    if data_validade is not None:
        agrotoxico_antigo["Data_validade"] = data_validade
    
    return db.atualizar_agrotoxico(
        id=id,
        Lote=agrotoxico_antigo["Lote"],
        Status=agrotoxico_antigo["Status"],
        Data_fabricação=agrotoxico_antigo["Data_fabricação"],
        Data_validade=agrotoxico_antigo["Data_validade"]
    )

@app.delete("/del_agrotoxico/{id}")
def deletar_agrotoxico_endpoint(id: int):
    return db.deletar_agrotoxico(id)

@app.post("/add_entidade/")
def adicionar_entidade_endpoint(nome: str, cpfcnpj: str, tipo: str):
    return db.adicionar_entidade(nome, cpfcnpj, tipo)

@app.get("/entidade/")
def buscar_entidade_id(id: int):
    resultado = db.buscar_entidade_id(id)
    if resultado is None:
        return {"erro": "Entidade não encontrada"}
    return resultado

@app.put("/att_entidade")
def atualizar_entidade_endpoint(id: int, nome: str = None, cpfcnpj: str = None, tipo: str = None):
    if id is None:
        return {"erro": "ID não informado"}
    entidade_antiga = db.buscar_entidade_id(id)
    if entidade_antiga is None:
        return {"erro": "Entidade não encontrada"}
    if nome is not None:
        entidade_antiga["Nome"] = nome
    if cpfcnpj is not None:
        entidade_antiga["CPFCNPJ"] = cpfcnpj
    if tipo is not None:
        entidade_antiga["Tipo"] = tipo
        
    return db.atualizar_entidade(
        id=id,
        Nome=entidade_antiga["Nome"],
        CPFCNPJ=entidade_antiga["CPFCNPJ"],
        Tipo=entidade_antiga["Tipo"]
    )


@app.get("/busca_universal")
def busca_universal(tabela: str, campo: str, valor: str):
    resultado = db.buscar_universal(tabela, campo, valor)
    return resultado

@app.get("/agrotoxico/{id}/historico")
def buscar_historico_agrotoxico(id: int):
    resultado = db.buscar_historico_agrotoxico(id)
    return resultado

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
