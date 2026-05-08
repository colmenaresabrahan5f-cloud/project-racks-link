from fastapi import FastAPI
from api.routes.roles_usuario import router as r_roles_usuario
from api.routes.user import router as r_seguridad_usuario
from api.routes.auth import router as r_auth

app = FastAPI()

app.include_router(r_roles_usuario, prefix='/v1')
app.include_router(r_seguridad_usuario, prefix='/v1')
app.include_router(r_auth, prefix='/v1')

@app.get("/")
async def root():
    return {"message": "Hello World"}