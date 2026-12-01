from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, field_validator
from enum import Enum
from typing import Optional
import re

# Inicializar la aplicación FastAPI
app = FastAPI(title="API de Registro de Usuarios", version="1.0.0")

# Simulación de base de datos en memoria
usuarios_db: dict = {}


class Rol(str, Enum):
    """Enum para definir los roles permitidos."""
    USUARIO = "usuario"
    ADMIN = "admin"


class UsuarioCreate(BaseModel):
    """Modelo de Pydantic para validar los datos de registro."""
    nombre: str
    email: EmailStr
    password: str
    rol: Optional[Rol] = Rol.USUARIO

    @field_validator("password")
    @classmethod
    def validar_password(cls, v: str) -> str:
        """Valida que la contraseña tenga al menos 8 caracteres."""
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v

    @field_validator("nombre")
    @classmethod
    def validar_nombre(cls, v: str) -> str:
        """Valida que el nombre no esté vacío y tenga al menos 2 caracteres."""
        if len(v.strip()) < 2:
            raise ValueError("El nombre debe tener al menos 2 caracteres")
        return v.strip()


class UsuarioResponse(BaseModel):
    """Modelo de respuesta para el usuario registrado."""
    nombre: str
    email: str
    rol: str
    message: str


@app.post("/usuarios", response_model=UsuarioResponse, status_code=201)
def registrar_usuario(usuario: UsuarioCreate):
    """
    Endpoint para registrar un nuevo usuario.
    
    - **nombre**: Nombre del usuario (mínimo 2 caracteres)
    - **email**: Correo electrónico válido
    - **password**: Contraseña (mínimo 8 caracteres)
    - **rol**: Rol del usuario, por defecto 'usuario'. Solo puede ser 'usuario' o 'admin'
    """
    # Verificar si el email ya existe en la base de datos
    if usuario.email in usuarios_db:
        raise HTTPException(
            status_code=409,
            detail="El usuario con este email ya existe"
        )

    # Guardar el usuario en la base de datos simulada
    usuarios_db[usuario.email] = {
        "nombre": usuario.nombre,
        "email": usuario.email,
        "password": usuario.password,  # En producción, usar hash de contraseña
        "rol": usuario.rol.value
    }

    # Retornar mensaje de éxito
    return UsuarioResponse(
        nombre=usuario.nombre,
        email=usuario.email,
        rol=usuario.rol.value,
        message="Usuario registrado exitosamente"
    )


@app.get("/usuarios/{email}", response_model=UsuarioResponse)
def obtener_usuario(email: str):
    """
    Endpoint para obtener un usuario por su email.
    """
    if email not in usuarios_db:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado"
        )
    
    usuario = usuarios_db[email]
    return UsuarioResponse(
        nombre=usuario["nombre"],
        email=usuario["email"],
        rol=usuario["rol"],
        message="Usuario encontrado"
    )


# =============================================================================
# INSTRUCCIONES DE EJECUCIÓN Y PRUEBA
# =============================================================================
#
# 1. INSTALACIÓN DE DEPENDENCIAS:
#    Ejecuta el siguiente comando en tu terminal:
#    pip install fastapi uvicorn pydantic[email]
#
# 2. EJECUTAR EL SERVIDOR CON UVICORN:
#    Desde la carpeta donde está este archivo (main.py), ejecuta:
#    uvicorn main:app --reload --host 0.0.0.0 --port 8000
#
#    Esto iniciará el servidor en http://localhost:8000
#    La documentación interactiva (Swagger UI) estará disponible en:
#    http://localhost:8000/docs
#
# 3. PROBAR EL ENDPOINT DE REGISTRO CON CURL:
#
#    a) Registrar un usuario con rol por defecto ('usuario'):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Juan Pérez",
#             "email": "juan.perez@example.com",
#             "password": "contraseña123"
#           }'
#
#    b) Registrar un usuario con rol 'admin':
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Ana García",
#             "email": "ana.garcia@example.com",
#             "password": "contraseña456",
#             "rol": "admin"
#           }'
#
#    c) Intentar registrar un usuario con email duplicado (debe retornar error 409):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Juan Pérez",
#             "email": "juan.perez@example.com",
#             "password": "contraseña123"
#           }'
#
#    d) Intentar registrar con contraseña inválida (menos de 8 caracteres, debe retornar error 422):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Carlos López",
#             "email": "carlos.lopez@example.com",
#             "password": "123"
#           }'
#
#    e) Intentar registrar con email inválido (debe retornar error 422):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "María Rodríguez",
#             "email": "email-invalido",
#             "password": "contraseña123"
#           }'
#
#    f) Intentar registrar con rol inválido (debe retornar error 422):
#    curl -X POST http://localhost:8000/usuarios \
#         -H "Content-Type: application/json" \
#         -d '{
#             "nombre": "Pedro Sánchez",
#             "email": "pedro.sanchez@example.com",
#             "password": "contraseña123",
#             "rol": "superadmin"
#           }'
#
# 4. PROBAR EL ENDPOINT DE OBTENER USUARIO CON CURL:
#    curl -X GET http://localhost:8000/usuarios/juan.perez@example.com
#
# 5. PROBAR DESDE EL NAVEGADOR:
#    - Abre tu navegador y ve a http://localhost:8000/docs
#    - Selecciona el endpoint POST /usuarios
#    - Haz clic en "Try it out"
#    - Ingresa los datos en el campo "Body"
#    - Haz clic en "Execute"
#    - Verás la respuesta JSON con el estado 201 si es exitoso
#
# 6. RESPUESTAS ESPERADAS:
#
#    Éxito (201 Created):
#    {
#        "nombre": "Juan Pérez",
#        "email": "juan.perez@example.com",
#        "rol": "usuario",
#        "message": "Usuario registrado exitosamente"
#    }
#
#    Error de email duplicado (409 Conflict):
#    {
#        "detail": "El usuario con este email ya existe"
#    }
#
#    Error de validación (422 Unprocessable Entity):
#    {
#        "detail": [
#            {
#                "loc": ["body", "password"],
#                "msg": "La contraseña debe tener al menos 8 caracteres",
#                "type": "value_error"
#            }
#        ]
#    }
#
# =============================================================================
