from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import summarize_email
# Initialize the FastAPI application
app = FastAPI(title="Email NLP API", version="1.0.0")

# Add CORS middleware to allow cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Include the summarize email router
app.include_router(summarize_email.router)

# Health check endpoint
@app.get("/")
def health_check():
    return {"ok": True, "docs": "/docs"}

# Run the application with uvicorn when executed directly
if __name__ == "__main__":  # pragma: no cover
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
