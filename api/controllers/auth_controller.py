from fastapi import HTTPException, status
from api.repository.user import UserRepository
from api.repository.auth import RepoAuth
from api.utils.send_mail import SendMail
from jose import JWTError, jwt, ExpiredSignatureError
from api.utils.env_keys import SECRET_KEY, ALGORITHM
from datetime import datetime, timedelta
import bcrypt
import hashlib

TIME_EXPIRE_ACCESS_TOKEN = 15 # minutos
TIME_EXPIRE_REFRESH_TOKEN = 60 * 24 * 7 # minutos (7 dias)

# Funcion para decodificar el hash
def checkkpw_refresh_token(refresh_token: str, hash_token: str):
    # 1. Convertimos el token recibido a SHA-256 (igual que al crearlo)
    token_to_verify = hashlib.sha256(refresh_token.encode('utf-8')).hexdigest()
    
    # 2. Comparamos el hash de SHA-256 contra el hash almacenado en la BD
    # Importante: encode('utf-8') en ambos para que bcrypt trabaje con bytes
    if bcrypt.checkpw(token_to_verify.encode('utf-8'), hash_token.encode('utf-8')):
        return True
        
    return False

def check_expiretime_refresh_token(expire_time: datetime):
    if expire_time > datetime.utcnow():
        return True
    return False

def hash_refresh_token(refresh_token: str):
    # 1. Convertimos el token largo a un hash SHA-256 (longitud fija)
    # Esto asegura que siempre sea menor a 72 bytes
    token_hash = hashlib.sha256(refresh_token.encode('utf-8')).hexdigest()
    
    # 2. Generamos el salt y hasheamos con bcrypt
    salt = bcrypt.gensalt()
    hashed_token = bcrypt.hashpw(token_hash.encode('utf-8'), salt)
    
    # 3. Retornamos como string para guardar en BD
    return hashed_token.decode('utf-8')

class AuthController:
    @staticmethod
    def check_email(email: str):
        response = UserRepository().check_user_exists_by_email(email)

        if response:
            return True
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El correo no se encuentra registrado."
        )

    @staticmethod
    def send_email_code(email: str):
        user = UserRepository().get_user_by_email(email)

        if user:
            code = RepoAuth().save_check_code(user.id_usuario)
            response = SendMail().send_security_code_email(receiver=email, code=code)

            if response:
                return True
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Error al enviar el código de verificación."
            )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El correo no se encuentra registrado."
        )

    @staticmethod
    def verify_code(email: str, code: str):
        user = UserRepository().get_user_by_email(email)

        if user:
            validated_code = RepoAuth().check_code(user.id_usuario, code)
            if validated_code:
                if validated_code.tiempo_expiracion > datetime.utcnow():
                    return True
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El código ha expirado.")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Código de verificación inválido.")
        
    @staticmethod
    def verify_session(access_token: str, refresh_token: str):
        payload = jwt.decode(access_token, SECRET_KEY, algorithms=[ALGORITHM])

        print("continuamos ....")

    @staticmethod
    def validated_refresh_token(refresh_token: str, user_id):
        data_token = RepoAuth().check_refresh_token(user_id)
        print(data_token)

        if not data_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sesion expirada. Vuela a iniciar sesion"
            )
        
        if not checkkpw_refresh_token(refresh_token, data_token.refresh_token):
            # revocamos el refresh token
            RepoAuth().revoke_refresh_token(user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sesion expirada. Vuelva a iniciar sesion"
            )
        
        if not check_expiretime_refresh_token(data_token.expiretime_refresh_token):
            # revocamos el refresh token
            RepoAuth().revoke_refresh_token(user_id)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sesion expirada. Vuela a iniciar sesion"
            )
         
        return True
    
    @staticmethod
    def generated_tokens(payload: dict):
        # actualizamos la fecha de expiracion del access token
        payload["exp"] = datetime.utcnow() + timedelta(minutes=TIME_EXPIRE_ACCESS_TOKEN)

        access_token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

        # actualizamos la fecha de expiracion del refresh token
        expire_time_refresh_token = datetime.utcnow() + timedelta(minutes=TIME_EXPIRE_REFRESH_TOKEN)
        payload["exp"] = expire_time_refresh_token

        refresh_token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

        # Guardamos el refresh token hasheado en la BD
        hashed_refresh_token = hash_refresh_token(refresh_token)

        RepoAuth().renew_refresh_token(user_id=payload.get("sub"), new_refresh_token=hashed_refresh_token, expire_time=expire_time_refresh_token)

        return access_token, refresh_token
    
    @staticmethod
    def get_user_id_and_roles_by_email(email: str):
        user_id, roles = RepoAuth().get_user_and_roles_by_email(email)

        if user_id:
            return user_id, roles
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El correo no se encuentra registrado."
        )