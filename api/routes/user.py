from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, EmailStr
from typing import Annotated
from jose import jwt, JWTError, ExpiredSignatureError

from api.utils.env_keys import ALGORITHM, SECRET_KEY
from api.controllers.user_controller import UserController

class UserCreate(BaseModel):
    email: EmailStr
    roles: list

router = APIRouter()

oauth_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_token(token_header: Annotated[str, Depends(oauth_scheme)]):
    if not token_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticacion invalido",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return token_header

def require_permission(required_permissions: list):
    def get_current_user(token: Annotated[str, Depends(get_token)]):
        try:
            payload = jwt.decode(token, key=SECRET_KEY, algorithms=[ALGORITHM])

            user_id = payload.get("sub")
            user_role = payload.get("role")

            if user_id is None or user_role is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, 
                    detail="Token de autenticacion invalido"
                )
            
            user_permissions = UserController.get_user_permissions(user_id)
            
            # Permission validation
            if not any(perm in required_permissions for perm in user_permissions):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN, 
                    detail="Permisos insuficientes para acceder a este recurso"
                )
            
            return {
                "user_id": user_id, 
                "user_role": user_role, 
                "permissions": user_permissions
            }

        except ExpiredSignatureError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expirado")
        except JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token invalido")
        except HTTPException as http_exc:
            raise http_exc
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
    
    return get_current_user


@router.post(path="/register", status_code=status.HTTP_201_CREATED) # Cambiado: /registro -> /register
async def register_user(
    user_data: UserCreate, 
    current_user: Annotated[dict, Depends(require_permission(["crear_usuario"]))]
):
    try:
        response = UserController.create_user(user_data.email, user_data.roles)

        if response is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, 
                detail="Error al crear usuario"
            )

        response_email = UserController.send_email(user_data.email)
        if not response_email:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Error al enviar el mensaje")
        
        return {"message": "Usuario registrado exitosamente!"}

    except HTTPException as http_exc:
        raise http_exc
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))