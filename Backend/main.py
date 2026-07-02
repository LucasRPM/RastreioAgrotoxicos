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
    return {"TESTE"}

@app.get("/agrotoxico/{id}")
def read_agrotoxico(id: int):
    resultado = db.buscar_agrotoxico_id(id)
    if resultado is None:
        return {"erro": "Agrotóxico não encontrado"}
    return resultado

@app.get("/add_agrotoxico/{lote}/{status}/{data_fabricacao}/{data_validade}")
def adicionar_agrotoxico_endpoint(lote: str, status: str, data_fabricacao: str, data_validade: str):
    return db.adicionar_agrotoxico(lote, status, data_fabricacao, data_validade)

@app.get("/add_entidade/{nome}/{cpfcnpj}/{tipo}")
def adicionar_entidade_endpoint(nome: str, cpfcnpj: str, tipo: str):
    return db.adicionar_entidade(nome, cpfcnpj, tipo)

@app.get("/entidade/{id}")
def buscar_entidade_id(id: int):
    resultado = db.buscar_entidade_id(id)
    if resultado is None:
        return {"erro": "Entidade não encontrada"}
    return resultado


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
