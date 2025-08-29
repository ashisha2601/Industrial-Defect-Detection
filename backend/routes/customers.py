from fastapi import APIRouter, HTTPException, status, Depends, Query
from datetime import datetime
from typing import Optional
from bson import ObjectId

from database.mongodb import get_database
from models.schemas import CustomerUpdate, CustomerProfileUpdate, CustomerResponse, APIResponse, PaginatedResponse
from utils.auth import get_current_user_email

router = APIRouter()

@router.put("/profile", response_model=APIResponse)
async def update_customer_profile(
    profile_update: CustomerProfileUpdate,
    current_user_email: str = Depends(get_current_user_email)
):
    """Update customer profile information"""
    try:
        db = get_database()
        
        # Get current customer data
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Prepare update data by mapping frontend fields to backend structure
        update_data = {}
        profile_dict = profile_update.dict(exclude_unset=True)
        
        # Map frontend fields to backend database fields
        if "firstName" in profile_dict or "lastName" in profile_dict:
            # Update the contactPerson nested object
            contact_person = customer.get("contactPerson", {
                "phone": "0000000000",  # Default phone (10 digits)
                "role": "User"  # Default role
            })
            if "firstName" in profile_dict:
                contact_person["firstName"] = profile_dict["firstName"]
            if "lastName" in profile_dict:
                contact_person["lastName"] = profile_dict["lastName"]
            # Ensure required fields are present
            if "phone" not in contact_person or not contact_person["phone"] or len(contact_person["phone"]) < 10:
                contact_person["phone"] = "0000000000"  # 10 digits minimum
            if "role" not in contact_person or not contact_person["role"]:
                contact_person["role"] = profile_dict.get("designation", "User")
            update_data["contactPerson"] = contact_person
            
            # Also update top-level fields for frontend compatibility
            if "firstName" in profile_dict:
                update_data["first_name"] = profile_dict["firstName"]
            if "lastName" in profile_dict:
                update_data["last_name"] = profile_dict["lastName"]
        
        if "companyName" in profile_dict:
            update_data["companyName"] = profile_dict["companyName"]
            update_data["company_name"] = profile_dict["companyName"]  # Frontend compatibility
            
        if "industryName" in profile_dict:
            update_data["industry"] = profile_dict["industryName"]
            update_data["industry_name"] = profile_dict["industryName"]  # Frontend compatibility
            
        if "designation" in profile_dict:
            update_data["designation"] = profile_dict["designation"]
            
        if "gender" in profile_dict:
            update_data["gender"] = profile_dict["gender"]
        
        update_data["updatedAt"] = datetime.utcnow()
        
        # Update customer profile
        result = await db.customers.update_one(
            {"email": current_user_email},
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found or no changes made"
            )
        
        return APIResponse(
            success=True,
            message="Profile updated successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Profile update failed: {str(e)}"
        )

@router.get("/profile", response_model=CustomerResponse)
async def get_customer_profile(current_user_email: str = Depends(get_current_user_email)):
    """Get current customer profile"""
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
            detail=f"Failed to get profile: {str(e)}"
        )

@router.get("/usage", response_model=APIResponse)
async def get_customer_usage(current_user_email: str = Depends(get_current_user_email)):
    """Get customer usage statistics"""
    try:
        db = get_database()
        
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Get monthly uploads (reset monthly)
        current_month = datetime.utcnow().month
        current_year = datetime.utcnow().year
        
        monthly_uploads = await db.uploads.count_documents({
            "customerId": customer["customerId"],
            "uploadedAt": {
                "$gte": datetime(current_year, current_month, 1),
                "$lt": datetime(current_year, current_month + 1, 1) if current_month < 12 else datetime(current_year + 1, 1, 1)
            }
        })
        
        # Get total defects analyzed
        total_defects = await db.defects.count_documents({
            "customerId": customer["customerId"]
        })
        
        usage_data = {
            "monthlyUploads": monthly_uploads,
            "monthlyUploadLimit": customer["monthlyUploadLimit"],
            "totalImagesAnalyzed": customer["totalImagesAnalyzed"],
            "subscriptionPlan": customer["subscriptionPlan"],
            "subscriptionStatus": customer["subscriptionStatus"],
            "uploadUsagePercentage": (monthly_uploads / customer["monthlyUploadLimit"]) * 100
        }
        
        return APIResponse(
            success=True,
            message="Usage data retrieved successfully",
            data=usage_data
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get usage data: {str(e)}"
        )

@router.get("/defects", response_model=PaginatedResponse)
async def get_customer_defects(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    defect_type: Optional[str] = None,
    current_user_email: str = Depends(get_current_user_email)
):
    """Get paginated list of customer's defect analyses"""
    try:
        db = get_database()
        
        # Get customer ID
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Build filter
        filter_query = {"customerId": customer["customerId"]}
        if defect_type:
            filter_query["analysisResults.defectType"] = defect_type
        
        # Get total count
        total = await db.defects.count_documents(filter_query)
        
        # Calculate pagination
        skip = (page - 1) * size
        pages = (total + size - 1) // size
        
        # Get defects with pagination
        defects = await db.defects.find(filter_query).sort(
            "uploadedAt", -1
        ).skip(skip).limit(size).to_list(length=size)
        
        # Convert ObjectIds to strings
        for defect in defects:
            defect["id"] = str(defect["_id"])
            defect["customerId"] = str(defect["customerId"])
        
        return PaginatedResponse(
            items=defects,
            total=total,
            page=page,
            size=size,
            pages=pages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get defects: {str(e)}"
        )

@router.delete("/account", response_model=APIResponse)
async def delete_customer_account(current_user_email: str = Depends(get_current_user_email)):
    """Delete customer account and all associated data"""
    try:
        db = get_database()
        
        # Get customer ID
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        customer_id = customer["customerId"]
        
        # Delete all customer data
        await db.customers.delete_one({"email": current_user_email})
        await db.defects.delete_many({"customerId": customer_id})
        await db.uploads.delete_many({"customerId": customer_id})
        
        return APIResponse(
            success=True,
            message="Account deleted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Account deletion failed: {str(e)}"
        ) 