from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPBearer
from datetime import datetime, timedelta, timezone
from typing import List, Optional
from bson import ObjectId
import pytz

from database.mongodb import get_database
from utils.auth import get_current_user_email
from models.schemas import APIResponse, LoginHistoryResponse, DashboardActivityResponse

router = APIRouter()
security = HTTPBearer()

@router.get("/login-history", response_model=APIResponse)
async def get_login_history(
    current_user_email: str = Depends(get_current_user_email),
    limit: int = 50,
    offset: int = 0
):
    """Get login history for the current user"""
    try:
        db = get_database()
        
        # Get customer by email
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Get real login history from the database
        cursor = db.login_history.find(
            {"email": current_user_email}
        ).sort("timestamp", -1).skip(offset).limit(limit)
        
        login_history = []
        async for doc in cursor:
            # Convert UTC timestamp to Indian Standard Time
            ist_timezone = pytz.timezone('Asia/Kolkata')
            utc_timestamp = doc["timestamp"]
            if utc_timestamp.tzinfo is None:
                utc_timestamp = utc_timestamp.replace(tzinfo=pytz.UTC)
            ist_timestamp = utc_timestamp.astimezone(ist_timezone)
            
            # Convert ObjectId to string and add date/time fields in IST
            login_record = {
                "id": str(doc["_id"]),
                "email": doc.get("email", ""),
                "date": ist_timestamp.strftime("%Y-%m-%d"),
                "time": ist_timestamp.strftime("%H:%M:%S"),
                "ip_address": doc.get("ip_address", "Unknown"),
                "device_type": doc.get("device_type", "Unknown"),
                "browser": doc.get("browser", "Unknown"),
                "location": doc.get("location", "India"),
                "status": doc.get("status", "Success")
            }
            login_history.append(login_record)
        
        # Get total count for pagination
        total_count = await db.login_history.count_documents({"email": current_user_email})
        
        return APIResponse(
            success=True,
            message="Login history retrieved successfully",
            data={
                "login_history": login_history,
                "total_count": total_count,
                "limit": limit,
                "offset": offset
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get login history: {str(e)}"
        )

@router.get("/dashboard-history", response_model=APIResponse)
async def get_dashboard_history(
    current_user_email: str = Depends(get_current_user_email),
    limit: int = 50,
    offset: int = 0
):
    """Get dashboard activity history for the current user"""
    try:
        db = get_database()
        
        # Get customer by email
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Get real dashboard history from the defects collection
        cursor = db.defects.find(
            {"customerId": customer["customerId"]}
        ).sort("analyzedAt", -1).skip(offset).limit(limit)
        
        dashboard_history = []
        async for doc in cursor:
            # Convert UTC timestamp to Indian Standard Time
            ist_timezone = pytz.timezone('Asia/Kolkata')
            analyzed_at = doc.get("analyzedAt", datetime.utcnow())
            if analyzed_at.tzinfo is None:
                analyzed_at = analyzed_at.replace(tzinfo=pytz.UTC)
            ist_timestamp = analyzed_at.astimezone(ist_timezone)
            
            # Extract analysis results
            analysis_results = doc.get("analysisResults", {})
            defect_detected = analysis_results.get("defectDetected", False)
            confidence = analysis_results.get("confidenceLevel", 95)
            defect_type = analysis_results.get("defectType", "unknown")
            processing_time = doc.get("processingTime", 0)
            
            # Convert to dashboard history format
            dashboard_record = {
                "id": str(doc["_id"]),
                "date": ist_timestamp.strftime("%Y-%m-%d"),
                "time": ist_timestamp.strftime("%H:%M:%S"),
                "image_name": f"{defect_type}_analysis.jpg",
                "result": "Defective" if defect_detected else "Non-Defective",
                "confidence": confidence,
                "processing_time": f"{processing_time:.1f}s",
                "status": "Completed",
                "category": defect_type,
                "defect_percentage": analysis_results.get("severityScore", 0),
                "operational_impact": analysis_results.get("estimatedDowntime", 0)
            }
            dashboard_history.append(dashboard_record)
        
        # Get total count for pagination
        total_count = await db.defects.count_documents({"customerId": customer["customerId"]})
        
        return APIResponse(
            success=True,
            message="Dashboard history retrieved successfully",
            data={
                "dashboard_history": dashboard_history,
                "total_count": total_count,
                "limit": limit,
                "offset": offset
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get dashboard history: {str(e)}"
        )

@router.post("/log-login", response_model=APIResponse)
async def log_login_attempt(
    login_data: dict,
    current_user_email: str = Depends(get_current_user_email)
):
    """Log a login attempt (for future implementation)"""
    try:
        # This endpoint can be used to log login attempts
        # For now, we'll just return success
        # In a real implementation, you would save this to a login_history collection
        
        return APIResponse(
            success=True,
            message="Login attempt logged successfully",
            data={}
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to log login attempt: {str(e)}"
        )

@router.post("/log-dashboard-activity", response_model=APIResponse)
async def log_dashboard_activity(
    activity_data: dict,
    current_user_email: str = Depends(get_current_user_email)
):
    """Log dashboard activity (for future implementation)"""
    try:
        # This endpoint can be used to log dashboard activities
        # For now, we'll just return success
        # In a real implementation, you would save this to a dashboard_history collection
        
        return APIResponse(
            success=True,
            message="Dashboard activity logged successfully",
            data={}
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to log dashboard activity: {str(e)}"
        ) 