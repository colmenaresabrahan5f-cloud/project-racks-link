from fastapi import HTTPException, status
from api.repository.roles_query import RolesQuery


class ControladorRol:
    def __init__(self, nombre, descripcion):
        self._query = RolesQuery(nombre, descripcion)
        self.nombre_rol = nombre

    def verificar_existencia(self):
        # No uses try/except aquí si solo vas a imprimir el error,
        # deja que la excepción "viaje" hasta el cliente.
        respuesta = self._query.verificar_existencia()

        if respuesta:
            # Al NO estar dentro de un except, esto sí llegará al router
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"El rol '{self.nombre_rol}' ya existe"
            )

    def guardar_rol(self):
        # Este método ahora espera los datos limpios
        respuesta = self._query.guardar_role()

        if respuesta:
            return True

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Ocurrió un problema inesperado al guardar el rol'
        )