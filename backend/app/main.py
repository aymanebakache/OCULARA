# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine
from app.models import Base

from app.routers import user, cabinet, patient, doctors, secretary
from app.routers.appointments import router as agenda_router
from app.routers.gestion_rdv import router as gestion_rdv_router
from app.routers.queue import router as queue_router
from app.routers.examen_router import router as examen_router
from app.routers.conflicts import router as conflicts_router
from app.routers.sync import router as sync_router


# =====================================================
# APP INIT
# =====================================================

app = FastAPI(title="OCULARA API", version="1.0")


# =====================================================
# CORS
# =====================================================

origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# DB INIT
# =====================================================

Base.metadata.create_all(bind=engine)


# =====================================================
# ROUTERS
# =====================================================

app.include_router(user.router)
app.include_router(cabinet.router)
app.include_router(doctors.router)
app.include_router(patient.router)

app.include_router(agenda_router)
app.include_router(gestion_rdv_router)
app.include_router(secretary.router)
app.include_router(queue_router)

app.include_router(examen_router)
app.include_router(conflicts_router)
app.include_router(sync_router)


# =====================================================
# ROOT
# =====================================================

@app.get("/")
def root():
    return {"message": "API running"}