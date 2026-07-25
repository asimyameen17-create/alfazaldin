from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class PropertyBase(BaseModel):
    title: str
    price: float
    location: str
    property_type: str
    beds: Optional[int] = None
    baths: Optional[int] = None
    area: int
    purpose: str
    image_url: Optional[str] = None
    description: Optional[str] = None
    owner_name: str
    owner_phone: str
    is_verified: Optional[bool] = False
    is_featured: Optional[bool] = False

class PropertyCreate(PropertyBase):
    pass

class Property(PropertyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class InquiryBase(BaseModel):
    property_id: int
    client_name: str
    client_email: str
    client_phone: str
    message: str

class InquiryCreate(InquiryBase):
    pass

class Inquiry(InquiryBase):
    id: int
    created_at: datetime
    property: Optional[Property] = None

    class Config:
        from_attributes = True

class ConsultationBase(BaseModel):
    client_name: str
    client_email: str
    client_phone: str
    service_type: str
    message: Optional[str] = None
    preferred_date: str

class ConsultationCreate(ConsultationBase):
    pass

class Consultation(ConsultationBase):
    id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
