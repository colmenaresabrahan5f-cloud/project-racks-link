from fastapi import APIRouter, status, Depends, Response
from typing import Annotated

from api.controllers.auth_controller import AuthController
from api.utils.tokens import get_token_verify_session
from api.schemes.auth import RequestSendMail, RequestVerifyCode

# Definimos la ruta con prefijo y etiquetas para mejor organización en la documentación
router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", status_code=status.HTTP_200_OK)
def login(
    data: RequestSendMail, 
    auth_controller: Annotated[AuthController, Depends()]
):
    """
    Verifica el correo electrónico del usuario y envía un código de seguridad.
    """
    # El controlador se encarga de las verificaciones y excepciones
    auth_controller.check_email(data.email)
    auth_controller.send_email_code(data.email)
    
    return {"message": "Código de verificación enviado al correo."}
    
@router.post("/verify-code", status_code=status.HTTP_200_OK)
def verify_code(
    data: RequestVerifyCode, 
    auth_controller: Annotated[AuthController, Depends()],
    response: Response
):
    """
    Verifica que el código de seguridad sea válido y retorna los tokens de acceso.
    """
    auth_controller.verify_code(data.email, data.code)
    
    user_id, roles = auth_controller.get_user_id_and_roles_by_email(data.email)
    
    payload = {
        "sub": str(user_id),
        "roles": list(roles)
    }
    
    access_token, refresh_token = auth_controller.generated_tokens(payload)
    
    # Seteamos los headers de forma limpia usando el objeto response
    response.headers["Authorization"] = f"Bearer {access_token}"
    response.headers["X-Refresh-Token"] = refresh_token

    return {"message": "Código verificado correctamente."}

@router.post("/verify-session", status_code=status.HTTP_200_OK)
def verify_session(
    token_payload: Annotated[tuple, Depends(get_token_verify_session)],
    response: Response
):
    """
    Verifica la validez de la sesión actual a través de los tokens.
    """
    access_token, refresh_token = token_payload
    
    response.headers["Authorization"] = f"Bearer {access_token}"
    response.headers["X-Refresh-Token"] = refresh_token

    return {"message": "Sesión verificada correctamente."}
