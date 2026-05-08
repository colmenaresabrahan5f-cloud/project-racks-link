from api.config.connection_db import conexion_db
from api.models.postgresql import RolesAcceso

class RolesQuery:
    def __init__(self, nombre, descripcion):
        self.nombre = nombre
        self.descripcion = descripcion

    def guardar_role(self):
        with conexion_db() as conexion:
            nuevo_role = RolesAcceso(
                nombre = self.nombre,
                descripcion = self.descripcion
            )
            conexion.add(nuevo_role)
            conexion.commit()
            return True

    def verificar_existencia(self):
        with conexion_db() as conexion:
            rol = conexion.query(RolesAcceso).filter(
                RolesAcceso.nombre == self.nombre
            ).first()

            if rol:
                return True
            return False