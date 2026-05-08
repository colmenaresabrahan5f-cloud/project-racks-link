# funcion para generar un token de acceso y token de refresco al usuario
from jose import jwt
from datetime import datetime, timedelta, UTC
from api.utils.env_keys import SECRET_KEY, ALGORITHM

def generar_token(datos: dict, expiracion: int):
    payload = datos.copy()
    expiracion_timestamp = datetime.now(UTC) + timedelta(seconds=expiracion)

    token = jwt.encode({"exp": expiracion_timestamp, **payload}, SECRET_KEY, algorithm=ALGORITHM)

    return token

payload_prueba = {
    "sub": "4e2b5780-7f59-473e-9aec-d80496bee166",
    "role": ["admin"]
}

token_prueba = generar_token(payload_prueba, expiracion=3600) # 3600 segundos es 1 hora

print(token_prueba)