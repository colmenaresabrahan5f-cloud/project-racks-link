from fastapi import Header, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated, Tuple
from jose import JWTError, ExpiredSignatureError, jwt
from api.utils.env_keys import SECRET_KEY, ALGORITHM
from api.controllers.auth_controller import AuthController

oauth_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_token_verify_session(
    token_header: Annotated[str, Depends(oauth_scheme)],
    auth_controller: Annotated[AuthController, Depends()],
    x_refresh_token: Annotated[str | None, Header()] = None
) -> Tuple[str, str]:
    """
    Dependencia para verificar la sesión. 
    Si el access token expiró, intenta usar el refresh token para generar nuevos.
    Retorna (access_token, refresh_token).
    """
    try:
        # Intentamos decodificar el access token
        payload = jwt.decode(token_header, key=SECRET_KEY, algorithms=[ALGORITHM])
        
        # Si es válido y no hay refresh token en el header, usamos el original si estuviera disponible
        # Pero lo más seguro es devolver lo que recibimos si sigue siendo válido.
        return token_header, x_refresh_token or ""

    except ExpiredSignatureError:
        # Si el access token expiró, verificamos si tenemos un refresh token
        if not x_refresh_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="La sesión ha expirado y no se proporcionó refresh token."
            )
        
        try:
            # Decodificamos el refresh token para obtener el sub (user_id)
            payload = jwt.decode(x_refresh_token, key=SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get("sub")
            
            # Validamos el refresh token contra la DB
            if auth_controller.validated_refresh_token(x_refresh_token, user_id):
                # Generamos un nuevo par de tokens
                # Limpiamos el payload de campos automáticos como 'exp' antes de regenerar
                new_payload = {k: v for k, v in payload.items() if k not in ["exp", "iat", "nbf"]}
                return auth_controller.generated_tokens(new_payload)
            
        except ExpiredSignatureError:
             raise HTTPException(
                 status_code=status.HTTP_401_UNAUTHORIZED, 
                 detail="El token de refresco también ha expirado. Inicie sesión nuevamente."
             )
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Token de refresco inválido."
            )
            
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Token de acceso inválido."
        )
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, 
        detail="No se pudo validar la sesión."
    )