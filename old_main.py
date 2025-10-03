"""
BC Assessment Value Lookup API

This FastAPI application provides endpoints to lookup BC Assessment values
based on address queries from a CSV dataset.
"""

from fastapi import FastAPI, Query, HTTPException
from typing import Optional
import pandas as pd
import os
from pathlib import Path

app = FastAPI(
    title="BC Assessment Value Lookup API",
    description="A simple API to lookup BC Assessment values by address",
    version="1.0.0"
)

# Global variable to store the dataset
assessment_data: Optional[pd.DataFrame] = None

def load_assessment_data():
    """Load assessment data from CSV file"""
    global assessment_data
    csv_file = Path("assessments.csv")
    
    if not csv_file.exists():
        print("Warning: assessments.csv file not found. API will return errors for all queries.")
        return None
    
    try:
        assessment_data = pd.read_csv(csv_file)
        print(f"Loaded {len(assessment_data)} assessment records from assessments.csv")
        return assessment_data
    except Exception as e:
        print(f"Error loading assessments.csv: {e}")
        return None

# Load data on startup
load_assessment_data()

@app.on_event("startup")
async def startup_event():
    """Load data when the application starts"""
    load_assessment_data()

@app.get("/")
async def root():
    """
    Root endpoint that returns a welcome message and basic API information.
    """
    return {
        "message": "Welcome to the BC Assessment Value Lookup API",
        "version": "1.0.0",
        "endpoints": {
            "assessment_lookup": "/assessment?address=<address>",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }

@app.get("/assessment")
async def get_assessment_value(address: str = Query(..., description="Full address to lookup")):
    """
    Lookup the BC Assessment value for a given address.
    
    Args:
        address: The full address string to search for in the dataset
        
    Returns:
        JSON object containing the address and assessment value if found,
        or an error message if not found.
    """
    if assessment_data is None:
        raise HTTPException(
            status_code=503, 
            detail="Assessment data is not available. Please ensure assessments.csv exists."
        )
    
    if assessment_data.empty:
        raise HTTPException(
            status_code=503, 
            detail="Assessment dataset is empty."
        )
    
    # Search for the address (case-insensitive)
    matching_rows = assessment_data[
        assessment_data['address'].str.contains(address, case=False, na=False)
    ]
    
    if matching_rows.empty:
        # Try exact match as fallback
        exact_match = assessment_data[
            assessment_data['address'].str.lower() == address.lower()
        ]
        
        if exact_match.empty:
            return {"error": "Address not found in dataset."}
        else:
            matching_rows = exact_match
    
    # Return the first match
    result = matching_rows.iloc[0]
    
    return {
        "address": result['address'],
        "assessment_value": result['assessment_value']
    }

@app.get("/health")
async def health_check():
    """
    Health check endpoint to verify the API is running and data is loaded.
    """
    data_status = "loaded" if assessment_data is not None and not assessment_data.empty else "not_available"
    record_count = len(assessment_data) if assessment_data is not None else 0
    
    return {
        "status": "healthy",
        "data_status": data_status,
        "record_count": record_count
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)