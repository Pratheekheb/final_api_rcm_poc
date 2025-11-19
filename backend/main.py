from fastapi import FastAPI
from routers.request_router import router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="RCM Demo API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
