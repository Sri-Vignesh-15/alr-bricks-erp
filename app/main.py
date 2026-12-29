from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import auth, production, inventory, logistics, finance

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ALR Bricks ERP", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://alr-dummy-frontend.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(production.router)
app.include_router(inventory.router)
app.include_router(logistics.router)
app.include_router(finance.router)

@app.get("/")
def root():
    return {"message": "ALR Bricks ERP API is running"}