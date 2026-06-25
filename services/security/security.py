from passlib.context import CryptContext

# Configuración del contexto
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """Transforma la clave plana en un hash seguro"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica si la clave ingresada coincide con el hash de la DB"""
    return pwd_context.verify(plain_password, hashed_password)
