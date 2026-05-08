from api.config.connection_db import get_db
from api.models.postgresql import CodigosVerificacion, Usuarios, SeguridadUsuario, RolesAcceso, RolesUsuario
from datetime import datetime, timedelta
from sqlalchemy import and_, func
import uuid

class RepoAuth:
    def _generate_check_code(self) -> str:
        return str(uuid.uuid4())[:6]

    def save_check_code(self, user_id: int) -> str:
        with get_db() as db:
            code = self._generate_check_code()
            existing_code = db.query(CodigosVerificacion).filter(
                CodigosVerificacion.usuario_fk == user_id
            ).first()

            if existing_code:
                existing_code.codigo = code
                existing_code.tiempo_expiracion = datetime.utcnow() + timedelta(minutes=15)
                existing_code.fue_usado = False
                db.commit()
                return existing_code.codigo
            
            new_code = CodigosVerificacion(
                usuario_fk=user_id, 
                codigo=code, 
                fue_usado=False, 
                tiempo_expiracion=datetime.utcnow() + timedelta(minutes=15)
            )
            db.add(new_code)
            db.commit()
            return new_code.codigo
            
    def check_code(self, user_id: int, code: str):
        with get_db() as db:
            validated_code = db.query(CodigosVerificacion).filter(and_(
                CodigosVerificacion.usuario_fk == user_id, 
                CodigosVerificacion.codigo == code, 
                CodigosVerificacion.fue_usado == False
            )).first()

            if validated_code:
                validated_code.fue_usado = True
                db.commit()
                db.refresh(validated_code)
                return validated_code
            return None
        
    def check_code_expiration(self, id_code: int) -> bool:
        with get_db() as db:
            code = db.query(CodigosVerificacion).filter(
                CodigosVerificacion.id_codigo == id_code
            ).first()
            return bool(code and code.tiempo_expiracion > datetime.utcnow())
        
    def check_refresh_token(self, user_id: str):
        with get_db() as db:
            return db.query(SeguridadUsuario).filter(and_(
                SeguridadUsuario.usuario_fk == user_id,
                SeguridadUsuario.is_revoke_token == False
            )).first()
        
    def revoke_refresh_token(self, user_id: str) -> bool:
        with get_db() as db:
            token = db.query(SeguridadUsuario).filter(
                SeguridadUsuario.usuario_fk == user_id,
                SeguridadUsuario.is_revoke_token == False
            ).first()

            if token:
                token.is_revoke_token = True
                db.commit()
                return True
            return False
        
    def renew_refresh_token(self, user_id: str, new_refresh_token: str, expire_time: datetime) -> bool:
        with get_db() as db:
            token = db.query(SeguridadUsuario).filter(
                SeguridadUsuario.usuario_fk == user_id,
            ).first()

            if token:
                token.refresh_token = new_refresh_token
                token.expiretime_refresh_token = expire_time
                token.is_revoke_token = False
                db.commit()
                return True
            return False
        
    def get_user_and_roles_by_email(self, email: str): 
        with get_db() as db:
            user = db.query(Usuarios).filter(func.lower(Usuarios.correo) == email.lower()).first()
            if user:
                roles = db.query(RolesAcceso.nombre).join(
                    RolesUsuario, RolesUsuario.rol_fk == RolesAcceso.rol_id
                ).filter(RolesUsuario.usuario_fk == user.id_usuario).all()

                return user.id_usuario, [role.nombre for role in roles]
            return None, None