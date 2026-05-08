from api.config.connection_db import get_db
from api.models.postgresql import Usuarios, Permisos, PermisosRol, RolesAcceso, RolesUsuario, SeguridadUsuario
from sqlalchemy import func

class UserRepository:
    def find_and_verify_user(self, user_id: int):
        with get_db() as session:
            return session.query(Usuarios).filter(Usuarios.id_usuario == user_id).first()
    
    def get_user_permissions(self, user_id: int):
        with get_db() as session:
            user_permissions = session.query(Permisos.permiso).join(
                PermisosRol, PermisosRol.permiso_fk == Permisos.id_permiso
            ).join(
                RolesAcceso, RolesAcceso.rol_id == PermisosRol.rol_fk
            ).join(
                RolesUsuario, RolesUsuario.rol_fk == RolesAcceso.rol_id
            ).join(
                Usuarios, Usuarios.id_usuario == RolesUsuario.usuario_fk
            ).filter(
                Usuarios.id_usuario == user_id
            ).all()

            return [permission[0] for permission in user_permissions] if user_permissions else None
    
    def check_user_exists_by_email(self, email: str) -> bool:
        with get_db() as session:
            user = session.query(Usuarios).filter(func.lower(Usuarios.correo) == email.lower()).first()
            return bool(user)
        
    def get_user_by_email(self, email: str):
        with get_db() as session:
            return session.query(Usuarios).filter(func.lower(Usuarios.correo) == email.lower()).first()
        
    def create_user(self, email: str, roles: list):
        with get_db() as session:
            new_user = Usuarios(correo=email)
            session.add(new_user)
            session.flush()  

            new_security = SeguridadUsuario(usuario_fk=new_user.id_usuario)
            session.add(new_security)
            session.flush() 

            for role_id in roles:
                new_user_role = RolesUsuario(
                    usuario_fk=new_user.id_usuario,
                    rol_fk=role_id
                )
                session.add(new_user_role)

            session.commit()
            return {
                "status": "success", 
                "message": "User created successfully", 
                "user_id": new_user.id_usuario
            }