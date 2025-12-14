from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routes import calls, appointments, settings
from app.config import settings as app_settings

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="AI Phone Agent API",
    description="Backend API for AI-powered phone agent system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(calls.router)
app.include_router(appointments.router)
app.include_router(settings.router)

@app.get("/")
def root():
    """Root endpoint"""
    return {
        "message": "AI Phone Agent API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.post("/setup")
async def initial_setup():
    """One-time setup to create VAPI assistant"""
    from app.services.vapi_service import vapi_service
    
    try:
        # Create VAPI assistant
        assistant = await vapi_service.create_assistant(
            business_name=app_settings.BUSINESS_NAME,
            business_hours=app_settings.BUSINESS_HOURS
        )
        
        # Link phone number
        phone = await vapi_service.create_phone_number(
            assistant_id=assistant["id"]
        )
        
        return {
            "success": True,
            "message": "Setup completed successfully!",
            "assistant_id": assistant["id"],
            "phone_number": phone.get("number"),
            "next_steps": [
                "Your AI phone agent is now ready to receive calls",
                "Test it by calling your Twilio number",
                "Monitor calls in the dashboard"
            ]
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": "Setup failed. Please check your API keys and try again."
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)