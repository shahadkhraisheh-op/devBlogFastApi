from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth_routes, user_routes
from app.routes import (
    get_routes,
    post_routes,
    put_routes,
    delete_routes
)

app = FastAPI(title="DevBlog API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(get_routes.router)
app.include_router(post_routes.router)
app.include_router(put_routes.router)
app.include_router(delete_routes.router)
app.include_router(auth_routes.router)
app.include_router(user_routes.router)

@app.get("/health", tags=["Health"])
def health_check():

    return {
        "status": "healthy"
    }
@app.get("/")
def root():
    return {"message": "DevBlog API is running"}