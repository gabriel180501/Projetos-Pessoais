from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from typing import List, Optional

from app import models, database, crud, schemas

# Cria tabelas (dev)
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(
    title="API Simples de Usuários",
    version="0.2.0",
    openapi_tags=[
        {"name": "health", "description": "Status e versão da API"},
        {"name": "users", "description": "CRUD de usuários"},
    ],
)

# Dependency
def get_db():
    yield from database.get_db()

# ---- Health / Version ----
@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}

@app.get("/version", tags=["health"])
def version():
    return {"version": app.version}

# ---- Users CRUD ----
@app.get("/users", response_model=List[schemas.UsuarioOut], tags=["users"])
def list_usuarios(
    skip: int = 0,
    limit: int = 50,
    q: Optional[str] = None,
    db=Depends(get_db),
):
    """
    Lista usuários com paginação e busca (nome/email).
    - **skip**: offset
    - **limit**: tamanho da página (máx. 100)
    - **q**: termo de busca
    """
    limit = min(limit, 100)
    users = crud.list_users(db, skip=skip, limit=limit, q=q)
    return users

@app.get("/users/count", tags=["users"])
def count_usuarios(q: Optional[str] = None, db=Depends(get_db)):
    total = crud.count_users(db, q=q)
    return {"count": total}

@app.get("/users/{user_id}", response_model=schemas.UsuarioOut, tags=["users"])
def get_usuario(user_id: int, db=Depends(get_db)):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado")
    return user

@app.post(
    "/users",
    response_model=schemas.UsuarioOut,
    status_code=status.HTTP_201_CREATED,
    tags=["users"]
)
def create_usuario(payload: schemas.UsuarioCreate, db=Depends(get_db)):
    # valida email único
    if crud.get_user_by_email(db, payload.email):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email já cadastrado")
    user = crud.create_user(db, payload.nome, payload.email)
    # Opcional: Location header
    headers = {"Location": f"/users/{user.id}"}
    return JSONResponse(status_code=status.HTTP_201_CREATED, content=schemas.UsuarioOut.model_validate(user).model_dump(), headers=headers)

@app.put("/users/{user_id}", response_model=schemas.UsuarioOut, tags=["users"])
def update_usuario(user_id: int, payload: schemas.UsuarioUpdate, db=Depends(get_db)):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado")

    # se for atualizar email, garantir unicidade
    if payload.email and payload.email != user.email:
        if crud.get_user_by_email(db, payload.email):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email já cadastrado")

    updated = crud.update_user(db, user, payload.nome, payload.email)
    return updated

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["users"])
def delete_usuario(user_id: int, db=Depends(get_db)):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuário não encontrado")
    crud.delete_user(db, user)
    return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=None)
