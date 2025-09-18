from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from src.contract_ingestion import routes as contract_routes
from src.ai_analysis import routes as analysis_routes
from src.prediction import routes as prediction_routes

app = FastAPI(
    title="Smart Contract Leakage Detection",
    description="AI-powered system for detecting contract leakages and potential revenue risks",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(contract_routes.router, prefix="/contracts", tags=["contracts"])
app.include_router(analysis_routes.router, prefix="/analysis", tags=["analysis"])
app.include_router(prediction_routes.router, prefix="/prediction", tags=["prediction"])

@app.get("/")
async def root():
    return {"message": "Welcome to Smart Contract Leakage Detection API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}