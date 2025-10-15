from fastapi import FastAPI
from app import models, database

# cria tabelas no startup (simples, para dev)
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="API Simples de Usuários")

@app.get("/")
def root():
    return {"message": "API funcionando"}
