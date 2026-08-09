from fastapi import FastAPI
from scalar_fastapi import get_scalar_api_reference

from app.routers import transaction_route

app = FastAPI(title="Transaction Froud Detector")

app.include_router(transaction_route.router)

@app.get("/health_check")
def health_check():
    return {"status": "healthy"}

@app.get("/scalar", include_in_schema=False)
def get_scalar():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Scalar API",
    )