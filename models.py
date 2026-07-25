import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Property(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    location = Column(String, nullable=False)
    property_type = Column(String, nullable=False) # Houses, Apartments, Commercial, Plots/Land
    beds = Column(Integer, nullable=True)
    baths = Column(Integer, nullable=True)
    area = Column(Integer, nullable=False) # in Sqft
    purpose = Column(String, nullable=False) # Buy, Rent
    image_url = Column(String, nullable=True)
    description = Column(String, nullable=True)
    owner_name = Column(String, nullable=False)
    owner_phone = Column(String, nullable=False)
    is_verified = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    inquiries = relationship("Inquiry", back_populates="property", cascade="all, delete-orphan")

class Consultation(Base):
    __tablename__ = "consultations"

    id = Column(Integer, primary_key=True, index=True)
    client_name = Column(String, nullable=False)
    client_email = Column(String, nullable=False)
    client_phone = Column(String, nullable=False)
    service_type = Column(String, nullable=False) # Stamp Paper, Deed Drafting, Power of Attorney, Registry, Mutation, Consultation
    message = Column(String, nullable=True)
    preferred_date = Column(String, nullable=False) # string like 'YYYY-MM-DD'
    status = Column(String, default="Pending") # Pending, Completed, Cancelled
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Inquiry(Base):
    __tablename__ = "inquiries"

    id = Column(Integer, primary_key=True, index=True)
    property_id = Column(Integer, ForeignKey("properties.id"), nullable=False)
    client_name = Column(String, nullable=False)
    client_email = Column(String, nullable=False)
    client_phone = Column(String, nullable=False)
    message = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    property = relationship("Property", back_populates="inquiries")
