from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File
from fastapi.responses import FileResponse
import os
import uuid
from datetime import datetime
from typing import List
import aiofiles
from PIL import Image
import io

from database.mongodb import get_database
from models.schemas import FileUploadResponse, APIResponse
from utils.auth import get_current_user_email
from config.settings import get_settings

router = APIRouter()

@router.post("/image", response_model=FileUploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    current_user_email: str = Depends(get_current_user_email)
):
    """Upload an image for defect analysis"""
    try:
        settings = get_settings()
        
        # Validate file type
        if file.content_type not in settings.allowed_image_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type {file.content_type} not allowed. Allowed types: {settings.allowed_image_types}"
            )
        
        # Validate file size
        if file.size > settings.max_file_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size {file.size} bytes exceeds maximum allowed size of {settings.max_file_size} bytes"
            )
        
        # Get customer ID
        db = get_database()
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Check monthly upload limit
        current_month = datetime.utcnow().month
        current_year = datetime.utcnow().year
        
        monthly_uploads = await db.uploads.count_documents({
            "customerId": customer["customerId"],
            "uploadedAt": {
                "$gte": datetime(current_year, current_month, 1),
                "$lt": datetime(current_year, current_month + 1, 1) if current_month < 12 else datetime(current_year + 1, 1, 1)
            }
        })
        
        if monthly_uploads >= customer["monthlyUploadLimit"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Monthly upload limit of {customer['monthlyUploadLimit']} reached"
            )
        
        # Generate unique filename
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4().hex}{file_extension}"
        
        # Create customer upload directory
        customer_upload_dir = os.path.join(settings.upload_dir, customer["customerId"])
        os.makedirs(customer_upload_dir, exist_ok=True)
        
        # Save file
        file_path = os.path.join(customer_upload_dir, unique_filename)
        
        # Read and validate image
        image_data = await file.read()
        
        try:
            # Validate image using PIL
            image = Image.open(io.BytesIO(image_data))
            image.verify()
            
            # Reset file pointer
            await file.seek(0)
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid image file: {str(e)}"
            )
        
        # Save file to disk
        async with aiofiles.open(file_path, 'wb') as f:
            await file.seek(0)
            content = await file.read()
            await f.write(content)
        
        # Create upload record in database
        upload_doc = {
            "customerId": customer["customerId"],
            "filename": unique_filename,
            "originalFilename": file.filename,
            "filePath": file_path,
            "fileSize": file.size,
            "contentType": file.content_type,
            "uploadedAt": datetime.utcnow(),
            "status": "uploaded"
        }
        
        result = await db.uploads.insert_one(upload_doc)
        
        # Update customer's monthly upload count
        await db.customers.update_one(
            {"_id": customer["_id"]},
            {"$inc": {"monthlyUploads": 1}}
        )
        
        return FileUploadResponse(
            filename=unique_filename,
            file_path=file_path,
            file_size=file.size,
            content_type=file.content_type,
            uploaded_at=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"File upload failed: {str(e)}"
        )

@router.get("/image/{filename}")
async def get_image(
    filename: str,
    current_user_email: str = Depends(get_current_user_email)
):
    """Get uploaded image by filename"""
    try:
        db = get_database()
        
        # Get customer ID
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Find upload record
        upload = await db.uploads.find_one({
            "filename": filename,
            "customerId": customer["customerId"]
        })
        
        if not upload:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found"
            )
        
        # Check if file exists
        if not os.path.exists(upload["filePath"]):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image file not found on disk"
            )
        
        return FileResponse(
            upload["filePath"],
            media_type=upload["contentType"],
            filename=upload["originalFilename"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve image: {str(e)}"
        )

@router.get("/list", response_model=APIResponse)
async def list_uploads(
    page: int = 1,
    size: int = 10,
    current_user_email: str = Depends(get_current_user_email)
):
    """List customer's uploaded images with pagination"""
    try:
        db = get_database()
        
        # Get customer ID
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Get total count
        total = await db.uploads.count_documents({"customerId": customer["customerId"]})
        
        # Calculate pagination
        skip = (page - 1) * size
        pages = (total + size - 1) // size
        
        # Get uploads with pagination
        uploads = await db.uploads.find({"customerId": customer["customerId"]}).sort(
            "uploadedAt", -1
        ).skip(skip).limit(size).to_list(length=size)
        
        # Convert ObjectIds to strings
        for upload in uploads:
            upload["id"] = str(upload["_id"])
            upload["customerId"] = str(upload["customerId"])
        
        return APIResponse(
            success=True,
            message="Uploads retrieved successfully",
            data={
                "uploads": uploads,
                "pagination": {
                    "total": total,
                    "page": page,
                    "size": size,
                    "pages": pages
                }
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list uploads: {str(e)}"
        )

@router.delete("/image/{filename}", response_model=APIResponse)
async def delete_image(
    filename: str,
    current_user_email: str = Depends(get_current_user_email)
):
    """Delete uploaded image"""
    try:
        db = get_database()
        
        # Get customer ID
        customer = await db.customers.find_one({"email": current_user_email})
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found"
            )
        
        # Find upload record
        upload = await db.uploads.find_one({
            "filename": filename,
            "customerId": customer["customerId"]
        })
        
        if not upload:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found"
            )
        
        # Delete file from disk
        if os.path.exists(upload["filePath"]):
            os.remove(upload["filePath"])
        
        # Delete upload record
        await db.uploads.delete_one({"_id": upload["_id"]})
        
        # Update customer's monthly upload count
        await db.customers.update_one(
            {"_id": customer["_id"]},
            {"$inc": {"monthlyUploads": -1}}
        )
        
        return APIResponse(
            success=True,
            message="Image deleted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete image: {str(e)}"
        ) 