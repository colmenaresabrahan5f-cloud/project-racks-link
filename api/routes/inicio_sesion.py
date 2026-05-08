from fastapi import APIRouter, HTTPException, status

router = APIRouter(tags=['inicio sesion'], prefix='/api/v1')

router.post(path='/auth/send_code', status_code=status.HTTP_200_OK)
def envio_de_codigo_por_email(correo_destino):
    pass

