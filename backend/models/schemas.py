from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Enums
class SubscriptionPlan(str, Enum):
    BASIC = "basic"
    PRO = "pro"
    ENTERPRISE = "enterprise"

class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    EXPIRED = "expired"

class DefectType(str, Enum):
    SCRATCH = "scratch"
    CRACK = "crack"
    DENT = "dent"
    CORROSION = "corrosion"
    DISCOLORATION = "discoloration"
    OTHER = "other"

# Base Models
class ContactPerson(BaseModel):
    firstName: str = Field(..., min_length=1, max_length=50)
    lastName: str = Field(..., min_length=1, max_length=50)
    phone: str = Field(..., min_length=8, max_length=20)  # More flexible phone validation
    role: str = Field(..., min_length=1, max_length=50)

class NotificationPreferences(BaseModel):
    email: bool = True
    sms: bool = False
    defectAlerts: bool = True

# Customer Models
class CustomerBase(BaseModel):
    companyName: str = Field(..., min_length=1, max_length=100)
    industry: str = Field(..., min_length=1, max_length=50)
    contactPerson: ContactPerson
    subscriptionPlan: SubscriptionPlan = SubscriptionPlan.BASIC
    notificationPreferences: NotificationPreferences = NotificationPreferences()

class CustomerCreate(CustomerBase):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    
    @validator('password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        if not any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in v):
            raise ValueError('Password must contain at least one special character')
        return v

# Alternative schema for frontend compatibility
class CustomerCreateFrontend(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    company_name: str = Field(..., min_length=1, max_length=100)
    industry_name: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=8, max_length=100)
    
    @validator('password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        if not any(c in '@$!%*?&' for c in v):
            raise ValueError('Password must contain at least one special character (@$!%*?&)')
        return v

class CustomerUpdate(BaseModel):
    companyName: Optional[str] = Field(None, min_length=1, max_length=100)
    industry: Optional[str] = Field(None, min_length=1, max_length=50)
    contactPerson: Optional[ContactPerson] = None
    subscriptionPlan: Optional[SubscriptionPlan] = None
    notificationPreferences: Optional[NotificationPreferences] = None

# Frontend-compatible profile update schema
class CustomerProfileUpdate(BaseModel):
    firstName: Optional[str] = Field(None, min_length=1, max_length=50)
    lastName: Optional[str] = Field(None, min_length=1, max_length=50)
    companyName: Optional[str] = Field(None, min_length=1, max_length=100)
    industryName: Optional[str] = Field(None, min_length=1, max_length=50)
    designation: Optional[str] = Field(None, max_length=50)
    gender: Optional[str] = Field(None, max_length=20)

class CustomerResponse(CustomerBase):
    id: str
    customerId: str
    email: str
    subscriptionStatus: SubscriptionStatus
    subscriptionStartDate: datetime
    subscriptionEndDate: Optional[datetime]
    monthlyUploads: int
    monthlyUploadLimit: int
    totalImagesAnalyzed: int
    defaultTheme: str = "dark"
    createdAt: datetime
    lastLogin: Optional[datetime]
    updatedAt: datetime

    class Config:
        from_attributes = True

# Authentication Models
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str

class TokenData(BaseModel):
    email: Optional[str] = None

# Defect Analysis Models
class DefectLocation(BaseModel):
    x: float = Field(..., ge=0)
    y: float = Field(..., ge=0)
    width: float = Field(..., gt=0)
    height: float = Field(..., gt=0)

class DefectAnalysis(BaseModel):
    defectDetected: bool
    defectType: Optional[DefectType] = None
    severityScore: Optional[int] = Field(None, ge=0, le=100)
    confidenceLevel: Optional[float] = Field(None, ge=0, le=100)
    defectLocation: Optional[DefectLocation] = None
    estimatedDowntime: Optional[float] = Field(None, ge=0)
    impactRadius: Optional[float] = Field(None, ge=0)
    description: Optional[str] = None

class DefectCreate(BaseModel):
    customerId: str
    imageId: str
    originalImage: str
    analysisResults: DefectAnalysis

class DefectResponse(BaseModel):
    id: str
    customerId: str
    imageId: str
    originalImage: str
    analysisResults: DefectAnalysis
    uploadedAt: datetime
    analyzedAt: datetime
    processingTime: float

    class Config:
        from_attributes = True

# File Upload Models
class FileUploadResponse(BaseModel):
    filename: str
    file_path: str
    file_size: int
    content_type: str
    uploaded_at: datetime

# API Response Models
class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None
    error: Optional[str] = None

class PaginatedResponse(BaseModel):
    items: List[dict]
    total: int
    page: int
    size: int
    pages: int

# History Models
class LoginHistoryCreate(BaseModel):
    customerId: str
    email: str
    ip_address: str
    device_type: str
    browser: str
    user_agent: str
    location: Optional[str] = None
    status: str  # "Success" or "Failed"
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class LoginHistoryResponse(BaseModel):
    id: str
    customerId: str
    email: str
    ip_address: str
    device_type: str
    browser: str
    user_agent: str
    location: Optional[str] = None
    status: str
    timestamp: datetime
    date: str
    time: str

    class Config:
        from_attributes = True

class DashboardActivityCreate(BaseModel):
    customerId: str
    email: str
    image_name: str
    result: str  # "Defective" or "Non-Defective"
    confidence: float
    processing_time: float
    status: str  # "Completed", "Failed", "Processing"
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class DashboardActivityResponse(BaseModel):
    id: str
    customerId: str
    email: str
    image_name: str
    result: str
    confidence: float
    processing_time: float
    status: str
    timestamp: datetime
    date: str
    time: str

    class Config:
        from_attributes = True 