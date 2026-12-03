from fastapi import FastAPI

app = FastAPI(
    title="FreelanceHub API",
    description="A Professional Freelancing Platform",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to FreelanceHub API",
        "status": "running"
    }