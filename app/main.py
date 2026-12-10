#  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
# uvicorn app.main:app --host 0.0.0.0 --port 8000


from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.routers import auth, admin, system, freelancers, skills, jobs, proposals, contracts, payments, reviews

app = FastAPI(
    title="FreelanceHub API",
    description="A Professional Freelancing Platform",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Convert FastAPI's default 422 validation errors into 400
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=400,
        content={
            "detail": jsonable_encoder(exc.errors())
        }
    )


app.include_router(auth.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(system.router, prefix="/api/v1")
app.include_router(freelancers.router, prefix="/api/v1")
app.include_router(skills.router, prefix="/api/v1")
app.include_router(jobs.router, prefix="/api/v1")
app.include_router(proposals.router, prefix="/api/v1")
app.include_router(contracts.router, prefix="/api/v1")
app.include_router(payments.router, prefix="/api/v1")
app.include_router(reviews.router, prefix="/api/v1")
@app.get("/")
def root():
    return {
        "message": "Welcome to FreelanceHub API",
        "status": "running"
    }
