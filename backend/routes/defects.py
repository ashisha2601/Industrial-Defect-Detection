from fastapi import APIRouter, HTTPException, status, Depends, Query, UploadFile, File, Form
from datetime import datetime
from typing import Optional
import time
from bson import ObjectId

from database.mongodb import get_database
from models.schemas import DefectCreate, DefectResponse, APIResponse, PaginatedResponse
from utils.auth import get_current_user_email
from services.ml_service import get_ml_service

router = APIRouter()

@router.post("/analyze", response_model=APIResponse)
async def analyze_defect_ml(
    image: UploadFile = File(...),
    category: str = Form(...),
    current_user_email: str = Depends(get_current_user_email)
):
    """Analyze uploaded image for defects using ML models"""
    try:
        start_time = time.time()
        
        # Validate file type
        if not image.content_type.startswith('image/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be an image"
            )
        
        # Get customer
        db = get_database()
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Get ML service
        ml_service = await get_ml_service()
        
        # Validate category
        available_categories = ml_service.get_available_categories()
        if category not in available_categories:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category '{category}' not available. Available categories: {available_categories}"
            )
        
        # Read image bytes
        image_bytes = await image.read()
        
        # Perform ML analysis
        analysis_result = await ml_service.full_analysis(image_bytes, category)
        
        if analysis_result.get('status') == 'error':
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"ML analysis failed: {analysis_result.get('error')}"
            )
        
        # Calculate processing time
        processing_time = time.time() - start_time
        analysis_result['processing_time'] = round(processing_time, 3)
        
        # Save analysis to database
        defect_doc = {
            "customerId": customer["customerId"],
            "imageId": str(ObjectId()),  # Generate unique image ID
            "originalImage": f"data:{image.content_type};base64,{analysis_result.get('defect_mask_image', '').split(',')[1] if ',' in analysis_result.get('defect_mask_image', '') else ''}",
            "analysisResults": {
                "defectDetected": bool(analysis_result['defect_percentage'] > 0),
                "defectType": category,
                "severityScore": float(analysis_result['defect_percentage']),
                "confidenceLevel": 95.0,  # High confidence from trained models
                "estimatedDowntime": float(analysis_result['operational_impact_percent']),
                "defectMaskImage": analysis_result['defect_mask_image']
            },
            "uploadedAt": datetime.utcnow(),
            "analyzedAt": datetime.utcnow(),
            "processingTime": float(processing_time)
        }
        
        # Insert defect record
        result = await db.defects.insert_one(defect_doc)
        
        # Update customer's total images analyzed
        await db.customers.update_one(
            {"_id": customer["_id"]},
            {"$inc": {"totalImagesAnalyzed": 1}}
        )
        
        # Prepare response
        analysis_result['defect_id'] = str(result.inserted_id)
        analysis_result['message'] = "Defect analysis completed successfully"
        
        return APIResponse(
            success=True,
            message="Defect analysis completed successfully",
            data=analysis_result
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze defect: {str(e)}"
        )

@router.get("/categories", response_model=APIResponse)
async def get_available_categories():
    """Get list of available model categories for defect detection"""
    try:
        ml_service = await get_ml_service()
        categories = ml_service.get_available_categories()
        
        return APIResponse(
            success=True,
            message="Available categories retrieved successfully",
            data={
                "categories": categories,
                "count": len(categories)
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get categories: {str(e)}"
        )

@router.get("/ml-health", response_model=APIResponse)
async def check_ml_health():
    """Check ML service health status"""
    try:
        ml_service = await get_ml_service()
        health_status = ml_service.health_check()
        
        return APIResponse(
            success=True,
            message="ML service health check completed",
            data=health_status
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"ML health check failed: {str(e)}"
        )

@router.post("/", response_model=DefectResponse)
async def create_defect_analysis(
    defect_data: DefectCreate,
    current_user_email: str = Depends(get_current_user_email)
):
    """Create a new defect analysis record"""
    try:
        db = get_database()
        
        # Get customer ID
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Prepare defect document
        defect_doc = {
            "customerId": customer["customerId"],
            "imageId": defect_data.imageId,
            "originalImage": defect_data.originalImage,
            "analysisResults": defect_data.analysisResults.dict(),
            "uploadedAt": datetime.utcnow(),
            "analyzedAt": datetime.utcnow(),
            "processingTime": 0.0  # Will be updated by analysis service
        }
        
        # Insert defect record
        result = await db.defects.insert_one(defect_doc)
        
        # Update customer's total images analyzed
        await db.customers.update_one(
            {"_id": customer["_id"]},
            {"$inc": {"totalImagesAnalyzed": 1}}
        )
        
        # Get the created defect with ID
        created_defect = await db.defects.find_one({"_id": result.inserted_id})
        created_defect["id"] = str(created_defect["_id"])
        created_defect["customerId"] = str(created_defect["customerId"])
        
        return DefectResponse(**created_defect)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create defect analysis: {str(e)}"
        )

@router.get("/{defect_id}", response_model=DefectResponse)
async def get_defect_by_id(
    defect_id: str,
    current_user_email: str = Depends(get_current_user_email)
):
    """Get a specific defect analysis by ID"""
    try:
        db = get_database()
        
        # Get customer ID
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Validate ObjectId
        if not ObjectId.is_valid(defect_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid defect ID format"
            )
        
        # Get defect
        defect = await db.defects.find_one({
            "_id": ObjectId(defect_id),
            "customerId": customer["customerId"]
        })
        
        if not defect:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Defect not found"
            )
        
        # Convert ObjectId to string
        defect["id"] = str(defect["_id"])
        defect["customerId"] = str(defect["customerId"])
        
        return DefectResponse(**defect)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get defect: {str(e)}"
        )

@router.get("/", response_model=PaginatedResponse)
async def get_defects(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    defect_detected: Optional[bool] = None,
    defect_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user_email: str = Depends(get_current_user_email)
):
    """Get paginated list of defects with filters"""
    try:
        db = get_database()
        
        # Get customer ID
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Build filter query
        filter_query = {"customerId": customer["customerId"]}
        
        if defect_detected is not None:
            filter_query["analysisResults.defectDetected"] = defect_detected
            
        if defect_type:
            filter_query["analysisResults.defectType"] = defect_type
            
        if start_date or end_date:
            date_filter = {}
            if start_date:
                date_filter["$gte"] = start_date
            if end_date:
                date_filter["$lte"] = end_date
            filter_query["uploadedAt"] = date_filter
        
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

@router.delete("/{defect_id}", response_model=APIResponse)
async def delete_defect(
    defect_id: str,
    current_user_email: str = Depends(get_current_user_email)
):
    """Delete a defect analysis record"""
    try:
        db = get_database()
        
        # Get customer ID
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Validate ObjectId
        if not ObjectId.is_valid(defect_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid defect ID format"
            )
        
        # Delete defect
        result = await db.defects.delete_one({
            "_id": ObjectId(defect_id),
            "customerId": customer["customerId"]
        })
        
        if result.deleted_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Defect not found"
            )
        
        # Update customer's total images analyzed
        await db.customers.update_one(
            {"_id": customer["_id"]},
            {"$inc": {"totalImagesAnalyzed": -1}}
        )
        
        return APIResponse(
            success=True,
            message="Defect analysis deleted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete defect: {str(e)}"
        )

@router.get("/stats/summary", response_model=APIResponse)
async def get_defect_summary(current_user_email: str = Depends(get_current_user_email)):
    """Get defect analysis summary statistics"""
    try:
        db = get_database()
        
        # Get customer ID
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Get total defects
        total_defects = await db.defects.count_documents({
            "customerId": customer["customerId"]
        })
        
        # Get defective vs non-defective counts
        defective_count = await db.defects.count_documents({
            "customerId": customer["customerId"],
            "analysisResults.defectDetected": True
        })
        
        non_defective_count = total_defects - defective_count
        
        # Get defect type distribution
        defect_types = await db.defects.aggregate([
            {"$match": {"customerId": customer["customerId"]}},
            {"$group": {
                "_id": "$analysisResults.defectType",
                "count": {"$sum": 1}
            }},
            {"$sort": {"count": -1}}
        ]).to_list(length=None)
        
        # Get average severity and confidence
        avg_stats = await db.defects.aggregate([
            {"$match": {"customerId": customer["customerId"]}},
            {"$group": {
                "_id": None,
                "avgSeverity": {"$avg": "$analysisResults.severityScore"},
                "avgConfidence": {"$avg": "$analysisResults.confidenceLevel"},
                "avgDowntime": {"$avg": "$analysisResults.estimatedDowntime"}
            }}
        ]).to_list(length=1)
        
        summary_data = {
            "totalAnalyses": total_defects,
            "defectiveCount": defective_count,
            "nonDefectiveCount": non_defective_count,
            "defectRate": (defective_count / total_defects * 100) if total_defects > 0 else 0,
            "defectTypeDistribution": defect_types,
            "averageSeverity": avg_stats[0]["avgSeverity"] if avg_stats else 0,
            "averageConfidence": avg_stats[0]["avgConfidence"] if avg_stats else 0,
            "averageDowntime": avg_stats[0]["avgDowntime"] if avg_stats else 0
        }
        
        return APIResponse(
            success=True,
            message="Defect summary retrieved successfully",
            data=summary_data
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get defect summary: {str(e)}"
        ) 