from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

def setup_cors(app: FastAPI):
    """
    Configures the 'Bouncer' rules for the application.
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:8501"],  
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )