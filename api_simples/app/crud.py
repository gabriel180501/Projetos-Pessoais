from typing import Optional, Sequence
from sqlalchemy.orm import Session
from sqlalchemy import select, or_
from .models import Usuario

def get_user(db: Session, user_id: int) -> Optional[Usuario]:
    return db.get(Usuario, user_id)

def get_user_by_email(db: Session, email: str) -> Optional[Usuario]:
    stmt = select(Usuario).where(Usuario.email == email)
    return db.execute(stmt).scalar_one_or_none()

def list_users(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    q: Optional[str] = None
) -> Sequence[Usuario]:
    stmt = select(Usuario)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(Usuario.nome.ilike(like), Usuario.email.ilike(like)))
    stmt = stmt.order_by(Usuario.id.asc()).offset(skip).limit(limit)
    return db.execute(stmt).scalars().all()

def count_users(db: Session, q: Optional[str] = None) -> int:
    # Contagem simples; para SQLite, um select().count_() pode variar
    # Aqui vamos só reaproveitar a query e contar no Python (OK para demo)
    return len(list_users(db, 0, 10_000_000, q))

def create_user(db: Session, nome: str, email: str) -> Usuario:
    obj = Usuario(nome=nome, email=email)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def update_user(db: Session, user: Usuario, nome: Optional[str], email: Optional[str]) -> Usuario:
    if nome is not None:
        user.nome = nome
    if email is not None:
        user.email = email
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def delete_user(db: Session, user: Usuario) -> None:
    db.delete(user)
    db.commit()

