from fastapi import FastAPI

from app.routers import auth, clubes, pistas, puntuaciones, valoraciones

app = FastAPI(
    title="Padel API",
    description="API REST para puntuar pistas y clubes de pádel",
    version="0.1.0",
)

app.include_router(auth.router)
app.include_router(clubes.router)
app.include_router(pistas.router)
app.include_router(puntuaciones.router)
app.include_router(valoraciones.router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
