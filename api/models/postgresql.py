from typing import Optional
import datetime
import uuid

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKeyConstraint, Index, Integer, PrimaryKeyConstraint, String, Text, UniqueConstraint, Uuid, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass


class Comunidades(Base):
    __tablename__ = 'comunidades'
    __table_args__ = (
        PrimaryKeyConstraint('id_comunidad', name='pk_id_comunidad'),
    )

    id_comunidad: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(250), nullable=False)
    estado: Mapped[str] = mapped_column(String(50), nullable=False, server_default=text("'activo'::character varying"))
    descripcion: Mapped[Optional[str]] = mapped_column(String(500))
    comunidad_url: Mapped[Optional[str]] = mapped_column(Text)

    comunidades_usuario: Mapped[list['ComunidadesUsuario']] = relationship('ComunidadesUsuario', back_populates='comunidades')


class Habilidades(Base):
    __tablename__ = 'habilidades'
    __table_args__ = (
        PrimaryKeyConstraint('id_habilidad', name='habilidades_pkey'),
    )

    id_habilidad: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    estado: Mapped[str] = mapped_column(String(50), nullable=False, server_default=text("'activo'::character varying"))
    descripcion: Mapped[Optional[str]] = mapped_column(Text)


class Paises(Base):
    __tablename__ = 'paises'
    __table_args__ = (
        PrimaryKeyConstraint('id_pais', name='paises_pkey'),
    )

    id_pais: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    codigo_iso: Mapped[Optional[str]] = mapped_column(String(5))

    estados: Mapped[list['Estados']] = relationship('Estados', back_populates='paises')


class Permisos(Base):
    __tablename__ = 'permisos'
    __table_args__ = (
        PrimaryKeyConstraint('id_permiso', name='pk_id_permiso'),
        UniqueConstraint('permiso', name='uq_permiso')
    )

    id_permiso: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    permiso: Mapped[str] = mapped_column(String(150), nullable=False)
    descripcion: Mapped[Optional[str]] = mapped_column(String(500))

    permisos_rol: Mapped[list['PermisosRol']] = relationship('PermisosRol', back_populates='permisos')


class RedesSociales(Base):
    __tablename__ = 'redes_sociales'
    __table_args__ = (
        PrimaryKeyConstraint('id_red_social', name='pk_id_red_social'),
    )

    id_red_social: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(150), nullable=False)


class RolesAcceso(Base):
    __tablename__ = 'roles_acceso'
    __table_args__ = (
        PrimaryKeyConstraint('rol_id', name='roles_acceso_pkey'),
        Index('idx_id_rol', 'rol_id', postgresql_include=['rol_id'])
    )

    rol_id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('public.gen_random_uuid()'))
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)
    estado: Mapped[str] = mapped_column(String(50), nullable=False, server_default=text("'activo'::character varying"))
    descripcion: Mapped[Optional[str]] = mapped_column(Text)

    permisos_rol: Mapped[list['PermisosRol']] = relationship('PermisosRol', back_populates='roles_acceso')
    roles_usuario: Mapped[list['RolesUsuario']] = relationship('RolesUsuario', back_populates='roles_acceso')


class SmptCorreos(Base):
    __tablename__ = 'smpt_correos'
    __table_args__ = (
        PrimaryKeyConstraint('id_smpt', name='pk_id_smpt'),
        Index('idx_id_smpt', 'id_smpt', postgresql_include=['id_smpt'])
    )

    id_smpt: Mapped[int] = mapped_column(Integer, primary_key=True)
    smpt: Mapped[str] = mapped_column(String(250), nullable=False)
    puerto: Mapped[int] = mapped_column(Integer, nullable=False)

    correos_corporativos: Mapped[list['CorreosCorporativos']] = relationship('CorreosCorporativos', back_populates='smpt_correos')


class Tecnologias(Base):
    __tablename__ = 'tecnologias'
    __table_args__ = (
        PrimaryKeyConstraint('id_tecnologia', name='pk_id_tecnologia'),
    )

    id_tecnologia: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String, nullable=False)
    estado: Mapped[str] = mapped_column(String(50), nullable=False, server_default=text("'activo'::character varying"))


class Usuarios(Base):
    __tablename__ = 'usuarios'
    __table_args__ = (
        CheckConstraint("correo::text ~ '^[A-Z0-9._%%+-]+@[A-Z0-9.-]+\\.[A-Z]{2,}$'::text", name='correo_es_valido'),
        PrimaryKeyConstraint('id_usuario', name='usuarios_pkey'),
        UniqueConstraint('correo', name='usuarios_correo_key'),
        Index('idx_correo', 'correo', postgresql_include=['correo']),
        Index('idx_id_usuario', 'id_usuario', postgresql_include=['id_usuario'])
    )

    id_usuario: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('public.gen_random_uuid()'))
    correo: Mapped[str] = mapped_column(String(150), nullable=False)

    codigos_verificacion: Mapped[list['CodigosVerificacion']] = relationship('CodigosVerificacion', back_populates='usuarios')
    comunidades_usuario: Mapped[list['ComunidadesUsuario']] = relationship('ComunidadesUsuario', back_populates='usuarios')
    correos_corporativos: Mapped[list['CorreosCorporativos']] = relationship('CorreosCorporativos', back_populates='usuarios')
    roles_usuario: Mapped[list['RolesUsuario']] = relationship('RolesUsuario', back_populates='usuarios')
    seguridad_usuario: Mapped['SeguridadUsuario'] = relationship('SeguridadUsuario', uselist=False, back_populates='usuarios')
    sesiones: Mapped[list['Sesiones']] = relationship('Sesiones', back_populates='usuarios')


class CodigosVerificacion(Base):
    __tablename__ = 'codigos_verificacion'
    __table_args__ = (
        ForeignKeyConstraint(['usuario_fk'], ['usuarios.id_usuario'], ondelete='CASCADE', name='codigos_verificacion_id_usuario_fkey'),
        PrimaryKeyConstraint('id_codigo', name='codigos_verificacion_pkey'),
        Index('idx_codigo_u', 'usuario_fk', postgresql_include=['usuario_fk'])
    )

    id_codigo: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('public.gen_random_uuid()'))
    usuario_fk: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    codigo: Mapped[str] = mapped_column(String(10), nullable=False)
    tiempo_expiracion: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    fue_usado: Mapped[Optional[bool]] = mapped_column(Boolean, server_default=text('false'))

    usuarios: Mapped['Usuarios'] = relationship('Usuarios', back_populates='codigos_verificacion')


class ComunidadesUsuario(Base):
    __tablename__ = 'comunidades_usuario'
    __table_args__ = (
        ForeignKeyConstraint(['comunidad_fk'], ['comunidades.id_comunidad'], name='fk_comunidad_comunidad_usuario'),
        ForeignKeyConstraint(['usuario_fk'], ['usuarios.id_usuario'], name='fk_usuario_comunidad_usuario'),
        PrimaryKeyConstraint('id_comunidad_usuario', name='pk_id_comunidad_usuario')
    )

    id_comunidad_usuario: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario_fk: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    comunidad_fk: Mapped[int] = mapped_column(Integer, nullable=False)

    comunidades: Mapped['Comunidades'] = relationship('Comunidades', back_populates='comunidades_usuario')
    usuarios: Mapped['Usuarios'] = relationship('Usuarios', back_populates='comunidades_usuario')


class CorreosCorporativos(Base):
    __tablename__ = 'correos_corporativos'
    __table_args__ = (
        ForeignKeyConstraint(['smpt_fk'], ['smpt_correos.id_smpt'], name='fk_correos_smpt'),
        ForeignKeyConstraint(['usuario_creador'], ['usuarios.id_usuario'], name='fk_usuario_creador'),
        PrimaryKeyConstraint('id_correo', name='pk_id_correo'),
        Index('idx_id_correo', 'id_correo', postgresql_include=['id_correo']),
        Index('idx_smpt', 'smpt_fk', postgresql_include=['smpt_fk']),
        Index('idx_u_c', 'usuario_creador', postgresql_include=['usuario_creador'])
    )

    id_correo: Mapped[int] = mapped_column(Integer, primary_key=True)
    correo: Mapped[str] = mapped_column(String(255), nullable=False)
    smpt_fk: Mapped[int] = mapped_column(Integer, nullable=False)
    tipo: Mapped[str] = mapped_column(String(255), nullable=False)
    estado: Mapped[str] = mapped_column(String(50), nullable=False, server_default=text("'activo'::character varying"))
    fecha_creacion: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    usuario_creador: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    descripcion: Mapped[Optional[str]] = mapped_column(String(300))

    smpt_correos: Mapped['SmptCorreos'] = relationship('SmptCorreos', back_populates='correos_corporativos')
    usuarios: Mapped['Usuarios'] = relationship('Usuarios', back_populates='correos_corporativos')


class Estados(Base):
    __tablename__ = 'estados'
    __table_args__ = (
        ForeignKeyConstraint(['pais_fk'], ['paises.id_pais'], ondelete='CASCADE', name='estados_pais_fk_fkey'),
        PrimaryKeyConstraint('id_estado', name='estados_pkey')
    )

    id_estado: Mapped[int] = mapped_column(Integer, primary_key=True)
    pais_fk: Mapped[int] = mapped_column(Integer, nullable=False)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    codigo_iso: Mapped[Optional[str]] = mapped_column(String(5))

    paises: Mapped['Paises'] = relationship('Paises', back_populates='estados')
    ciudades: Mapped[list['Ciudades']] = relationship('Ciudades', back_populates='estados')


class PermisosRol(Base):
    __tablename__ = 'permisos_rol'
    __table_args__ = (
        ForeignKeyConstraint(['permiso_fk'], ['roles_acceso.rol_id'], name='fk_permiso_r'),
        ForeignKeyConstraint(['rol_fk'], ['permisos.id_permiso'], name='fk_rol_p'),
        PrimaryKeyConstraint('id_permiso_rol', name='pk_id_permiso_r')
    )

    id_permiso_rol: Mapped[int] = mapped_column(Integer, primary_key=True)
    rol_fk: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    permiso_fk: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)

    roles_acceso: Mapped['RolesAcceso'] = relationship('RolesAcceso', back_populates='permisos_rol')
    permisos: Mapped['Permisos'] = relationship('Permisos', back_populates='permisos_rol')


class RolesUsuario(Base):
    __tablename__ = 'roles_usuario'
    __table_args__ = (
        ForeignKeyConstraint(['rol_fk'], ['roles_acceso.rol_id'], ondelete='CASCADE', name='roles_usuario_rol_fk_fkey'),
        ForeignKeyConstraint(['usuario_fk'], ['usuarios.id_usuario'], ondelete='CASCADE', name='roles_usuario_usuario_fk_fkey'),
        PrimaryKeyConstraint('rol_usuario_id', name='roles_usuario_pkey'),
        Index('idx_rol_r', 'rol_fk', postgresql_include=['rol_fk']),
        Index('idx_rol_u', 'usuario_fk', postgresql_include=['usuario_fk'])
    )

    rol_usuario_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario_fk: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    rol_fk: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)

    roles_acceso: Mapped[Optional['RolesAcceso']] = relationship('RolesAcceso', back_populates='roles_usuario')
    usuarios: Mapped[Optional['Usuarios']] = relationship('Usuarios', back_populates='roles_usuario')


class SeguridadUsuario(Base):
    __tablename__ = 'seguridad_usuario'
    __table_args__ = (
        ForeignKeyConstraint(['usuario_fk'], ['usuarios.id_usuario'], ondelete='CASCADE', name='seguridad_usuario_id_usuario_fkey'),
        PrimaryKeyConstraint('id_security', name='seguridad_usuario_pkey'),
        UniqueConstraint('usuario_fk', name='seguridad_usuario_id_usuario_key'),
        Index('idx_seg_u', 'usuario_fk')
    )

    id_security: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario_fk: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    fecha_creacion: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    estado: Mapped[str] = mapped_column(String(50), nullable=False, server_default=text("'activo'::character varying"))
    correo_verificado: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('false'), comment='campo para verificar si el correo ya se encuentra verificado, ejemplo, True')
    fecha_actualizacion: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    ultima_sesion: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)

    # refresh token
    refresh_token: Mapped[Optional[str]] = mapped_column(Text)
    expiretime_refresh_token: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime)
    is_revoke_token: Mapped[Optional[Boolean]] = mapped_column(Boolean, server_default=text('false'), comment='campo para verificar si el refresh token ha sido revocado, ejemplo, True')

    usuarios: Mapped['Usuarios'] = relationship('Usuarios', back_populates='seguridad_usuario')


class Sesiones(Base):
    __tablename__ = 'sesiones'
    __table_args__ = (
        ForeignKeyConstraint(['usuario_fk'], ['usuarios.id_usuario'], ondelete='CASCADE', name='sesiones_usuario_fk_fkey'),
        PrimaryKeyConstraint('id_sesion', name='sesiones_pkey'),
        Index('idx_id_sesion', 'id_sesion', postgresql_include=['id_sesion']),
        Index('idx_sesion_u', 'usuario_fk', postgresql_include=['usuario_fk'])
    )

    id_sesion: Mapped[int] = mapped_column(Integer, primary_key=True)
    fecha_creacion: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    tiempo_expiracion: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    usuario_fk: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid)
    dispositivo: Mapped[Optional[str]] = mapped_column(String(255))

    usuarios: Mapped[Optional['Usuarios']] = relationship('Usuarios', back_populates='sesiones')
    tokens: Mapped[list['Tokens']] = relationship('Tokens', back_populates='sesiones')


class Ciudades(Base):
    __tablename__ = 'ciudades'
    __table_args__ = (
        ForeignKeyConstraint(['estado_fk'], ['estados.id_estado'], ondelete='CASCADE', name='ciudades_estado_fk_fkey'),
        PrimaryKeyConstraint('id_ciudad', name='ciudades_pkey')
    )

    id_ciudad: Mapped[int] = mapped_column(Integer, primary_key=True)
    estado_fk: Mapped[int] = mapped_column(Integer, nullable=False)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    codigo_iso: Mapped[Optional[str]] = mapped_column(String(5))

    estados: Mapped['Estados'] = relationship('Estados', back_populates='ciudades')


class Tokens(Base):
    __tablename__ = 'tokens'
    __table_args__ = (
        ForeignKeyConstraint(['sesion_fk'], ['sesiones.id_sesion'], ondelete='CASCADE', name='tokens_id_sesion_fkey'),
        PrimaryKeyConstraint('id_token', name='tokens_pkey'),
        Index('idx_jti_acceso', 'jti_acceso', postgresql_include=['jti_acceso']),
        Index('idx_jti_refresh', 'jti_refresh', postgresql_include=['jti_refresh']),
        Index('idx_token_s', 'sesion_fk', postgresql_include=['sesion_fk'])
    )

    id_token: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, server_default=text('public.gen_random_uuid()'))
    token_actualizacion: Mapped[str] = mapped_column(Text, nullable=False)
    expiracion_actualizacion: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    token_acceso: Mapped[str] = mapped_column(Text, nullable=False)
    expiracion_acceso: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    sesion_fk: Mapped[int] = mapped_column(Integer, nullable=False)
    jti_acceso: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    jti_refresh: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)

    sesiones: Mapped['Sesiones'] = relationship('Sesiones', back_populates='tokens')
