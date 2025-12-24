#OM VIGHNHARTAYE NAMO NAMAH :
from fastapi import FastAPI 
from starlette.middleware.cors import CORSMiddleware

from app.api.healthcheck.status import router as healthRouter
from app.api.users.endpoints import router as user_Router
from app.api.auth.endpoints import router as auth_Router
from app.api.customers.endpoints import router as customer_Router



def include_routers(app):
    app.include_router(healthRouter)
    app.include_router(user_Router, prefix="/api/users")
    app.include_router(auth_Router, prefix="/api/auth")
    app.include_router(customer_Router, prefix="/api/customers") 

    return



def start_application():
    app = FastAPI(docs_url="/api/docs")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  
        allow_credentials=True,
        allow_methods=["*"],  
        allow_headers=["*"], 
    )


    include_routers(app)

    return app

app = start_application()