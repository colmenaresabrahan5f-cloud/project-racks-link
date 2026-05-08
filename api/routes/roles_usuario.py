from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from api.controllers.user_controller import UserController
from pydantic import BaseModel, StringConstraints
from typing import Optional, Annotated

class NuevoRoleUsuario(BaseModel):
    nombre: Annotated[str, StringConstraints(min_length=3, max_length=50, strip_whitespace=True)]
    descripcion: Optional[str] = None

router = APIRouter(tags=['roles de usuario'])

@router.post(path='/roles/usuario/', status_code=status.HTTP_201_CREATED)
async def crear_nuevo_role(datos_rol: NuevoRoleUsuario):
    try:
        controlador = ControladorRol(**datos_rol.model_dump())

        # verificar existencia del rol
        controlador.verificar_existencia()

        # guardar el rol
        controlador.guardar_rol()

        return JSONResponse(status_code=status.HTTP_201_CREATED, content={'message': 'Nuevo role creado'})
    except HTTPException as http:
        raise http
    except Exception as error:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(error))