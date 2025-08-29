from fastapi import APIRouter, HTTPException, status, Depends, Request
from fastapi.security import HTTPBearer
from datetime import datetime, timedelta
import uuid
from bson import ObjectId
import user_agents

from database.mongodb import get_database
from models.schemas import CustomerCreate, CustomerCreateFrontend, UserLogin, Token, CustomerResponse, APIResponse, LoginHistoryCreate
from utils.auth import get_password_hash, verify_password, create_access_token, get_current_user_email
from config.settings import get_settings

router = APIRouter()

@router.post("/register", response_model=APIResponse)
async def register_customer(customer_data: CustomerCreateFrontend):
    """Register a new customer"""
    try:
        db = get_database()
        
        # Check if email already exists
        existing_customer = await db.customers.find_one({"email": customer_data.email})
        if existing_customer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Generate unique customer ID
        customer_id = f"CUST_{uuid.uuid4().hex[:8].upper()}"
        
        # Hash password
        hashed_password = get_password_hash(customer_data.password)
        
        # Prepare customer document
        customer_doc = {
            "customerId": customer_id,
            "email": customer_data.email,
            "passwordHash": hashed_password,
            "companyName": customer_data.company_name,
            "industry": customer_data.industry_name,
            "contactPerson": {
                "firstName": customer_data.first_name,
                "lastName": customer_data.last_name,
                "phone": "",  # Will be updated later
                "role": "Owner"  # Default role
            },
            "subscriptionPlan": "basic",
            "subscriptionStatus": "active",
            "subscriptionStartDate": datetime.utcnow(),
            "subscriptionEndDate": datetime.utcnow() + timedelta(days=30),  # 30-day trial
            "monthlyUploads": 0,
            "monthlyUploadLimit": 100,  # Basic plan limit
            "totalImagesAnalyzed": 0,
            "defaultTheme": "dark",
            "notificationPreferences": {
                "email": True,
                "sms": False,
                "defectAlerts": True
            },
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        }
        
        # Insert customer into database
        result = await db.customers.insert_one(customer_doc)
        
        # Return success response (no token needed since user will login separately)
        return APIResponse(
            success=True,
            message="Customer registered successfully",
            data={
                "customerId": customer_id,
                "email": customer_data.email,
                "companyName": customer_data.company_name
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )

@router.post("/login")
async def login_customer(user_credentials: UserLogin, request: Request):
    """Authenticate customer and return access token"""
    try:
        db = get_database()
        
        # Find customer by email
        customer = await db.customers.find_one({"email": user_credentials.email})
        if not customer:
            # Log failed login attempt
            await log_failed_login_attempt(request, user_credentials.email)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Verify password
        if not verify_password(user_credentials.password, customer["passwordHash"]):
            # Log failed login attempt
            await log_failed_login_attempt(request, user_credentials.email)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Check subscription status
        if customer["subscriptionStatus"] != "active":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is not active. Please check your subscription."
            )
        
        # Update last login
        await db.customers.update_one(
            {"_id": customer["_id"]},
            {"$set": {"lastLogin": datetime.utcnow()}}
        )
        
        # Log successful login attempt
        await log_successful_login_attempt(request, customer)
        
        # Create access token
        settings = get_settings()
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": customer["email"]}, 
            expires_delta=access_token_expires
        )
        
        # Return token with user data for frontend compatibility
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.access_token_expire_minutes * 60,
            "user_id": str(customer["_id"]),
            "user": {
                "id": str(customer["_id"]),
                "email": customer["email"],
                "companyName": customer["companyName"],
                "firstName": customer["contactPerson"]["firstName"],
                "lastName": customer["contactPerson"]["lastName"]
            },
            "token": access_token  # Add this for frontend compatibility
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}"
        )

async def log_successful_login_attempt(request: Request, customer: dict):
    """Log a successful login attempt"""
    try:
        db = get_database()
        
        # Get client information
        client_ip = get_client_ip(request)
        user_agent_string = request.headers.get("user-agent", "")
        user_agent = user_agents.parse(user_agent_string)
        
        # Create login history entry
        login_history = LoginHistoryCreate(
            customerId=customer["customerId"],
            email=customer["email"],
            ip_address=client_ip,
            device_type=f"{user_agent.os.family} {user_agent.os.version_string}",
            browser=f"{user_agent.browser.family} {user_agent.browser.version_string}",
            user_agent=user_agent_string,
            location=None,  # Could be enhanced with IP geolocation
            status="Success",
            timestamp=datetime.utcnow()
        )
        
        # Save to database
        await db.login_history.insert_one(login_history.dict())
        
    except Exception as e:
        # Don't fail the login if logging fails
        print(f"Failed to log login attempt: {e}")

async def log_failed_login_attempt(request: Request, email: str):
    """Log a failed login attempt"""
    try:
        db = get_database()
        
        # Get client information
        client_ip = get_client_ip(request)
        user_agent_string = request.headers.get("user-agent", "")
        user_agent = user_agents.parse(user_agent_string)
        
        # Create login history entry
        login_history = LoginHistoryCreate(
            customerId="unknown",  # We don't know the customer ID for failed attempts
            email=email,
            ip_address=client_ip,
            device_type=f"{user_agent.os.family} {user_agent.os.version_string}",
            browser=f"{user_agent.browser.family} {user_agent.browser.version_string}",
            user_agent=user_agent_string,
            location=None,
            status="Failed",
            timestamp=datetime.utcnow()
        )
        
        # Save to database
        await db.login_history.insert_one(login_history.dict())
        
    except Exception as e:
        # Don't fail the login if logging fails
        print(f"Failed to log failed login attempt: {e}")

def get_client_ip(request: Request) -> str:
    """Extract client IP address from request"""
    # Check for forwarded headers (common with proxies)
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    
    # Check for real IP header
    real_ip = request.headers.get("x-real-ip")
    if real_ip:
        return real_ip
    
    # Fallback to client host
    return request.client.host if request.client else "unknown"

@router.get("/me", response_model=CustomerResponse)
async def get_current_customer_info(current_user_email: str = Depends(get_current_user_email)):
    """Get current customer information"""
    try:
        db = get_database()
        
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Convert ObjectId to string for response
        customer["id"] = str(customer["_id"])
        
        return CustomerResponse(**customer)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get customer info: {str(e)}"
        )

@router.post("/refresh", response_model=Token)
async def refresh_token(current_user_email: str = Depends(get_current_user_email)):
    """Refresh access token"""
    try:
        # Create new access token
        settings = get_settings()
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": current_user_email}, 
            expires_delta=access_token_expires
        )
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.access_token_expire_minutes * 60,
            user_id=current_user_email
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Token refresh failed: {str(e)}"
        ) 