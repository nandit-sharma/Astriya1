# backend/main.py
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
import os
from dotenv import load_dotenv

from backend.swisseph_utils import compute_nakshatra_birthdays
from backend.firestore_client import store_user, get_user, store_nakshatra_birthdays, get_user_events
from backend.scheduler import run_scheduler

# Load environment variables from .env file
load_dotenv()

app = FastAPI(
    title="Astriya API",
    description="API for calculating and celebrating Nakshatra birthdays.",
    version="0.1.0",
)

# --- Pydantic Models ---

class UserRegistration(BaseModel):
    uid: str = Field(..., description="Firebase Auth User ID.")
    name: str = Field(..., description="User's name.")
    birth_iso_local: str = Field(..., description="Birth date and time in ISO format (YYYY-MM-DDTHH:MM:SS) in local timezone.")
    birth_timezone: str = Field(..., description="User's birth timezone (e.g., 'America/New_York').")
    lat: float = Field(..., description="Latitude of the birthplace.")
    lon: float = Field(..., description="Longitude of the birthplace.")
    birth_time_known: bool = Field(..., description="Flag indicating if the exact birth time is known.")
    ayanamsha: str = Field("lahiri", description="Ayanamsha to use for calculations.")

class UserProfile(BaseModel):
    uid: str
    name: str
    birth_iso_local: str
    birth_timezone: str
    lat: float
    lon: float
    birth_time_known: bool

class Event(BaseModel):
    year: int
    nakshatra_index: int
    nakshatra_name: str
    utc_time: str
    local_time: str

# --- API Endpoints ---

@app.get("/", summary="Root endpoint", description="A welcome message to verify the server is running.")
async def read_root():
    return {"message": "Welcome to the Astriya Nakshatra Birthday API!"}

@app.post("/register", status_code=201, summary="Register a new user", description="Stores user birth details in Firestore.")
async def register_user(user: UserRegistration):
    try:
        user_id = store_user(user.uid, user.dict())
        return {"message": "User registered successfully", "uid": user_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to register user: {str(e)}")

@app.post("/compute", status_code=200, summary="Compute Nakshatra Birthdays", description="Computes and stores the next N Nakshatra birthdays for a user.")
async def compute_events(uid: str = Query(..., description="User ID for whom to compute events."), years: int = Query(5, description="Number of future years to compute.")):
    user_data = get_user(uid)
    if not user_data:
        raise HTTPException(status_code=404, detail="User not found.")

    try:
        # Compute the nakshatra birthdays
        events = compute_nakshatra_birthdays(
            birth_iso_local=user_data['birth_iso_local'],
            birth_timezone=user_data['birth_timezone'],
            lat=user_data['lat'],
            lon=user_data['lon'],
            num_years=years
        )
        
        # Store events in Firestore
        store_nakshatra_birthdays(uid, events)
        
        return {"message": f"Successfully computed and stored {len(events)} nakshatra birthdays.", "events": events}
    except Exception as e:
        # In a real app, log the error properly
        raise HTTPException(status_code=500, detail=f"An error occurred during computation: {str(e)}")

@app.get("/events", response_model=list[Event], summary="Get computed events", description="Retrieves stored Nakshatra birthday events for a user.")
async def get_events(uid: str = Query(..., description="User ID for whom to retrieve events.")):
    try:
        events = get_user_events(uid)
        if not events:
            raise HTTPException(status_code=404, detail="No events found for this user. Have you computed them yet?")
        return events
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve events: {str(e)}")

@app.post("/scheduler/run", status_code=200, summary="Run scheduled tasks", description="Endpoint for Cloud Scheduler to trigger yearly computations and notifications.")
async def trigger_scheduler():
    try:
        result = run_scheduler()
        return {"message": "Scheduler run completed successfully.", "details": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scheduler run failed: {str(e)}")
