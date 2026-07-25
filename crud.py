from sqlalchemy.orm import Session
import models, schemas

# Property CRUD
def get_property(db: Session, property_id: int):
    return db.query(models.Property).filter(models.Property.id == property_id).first()

def get_properties(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    purpose: str = None,
    property_type: str = None,
    location: str = None,
    min_price: float = None,
    max_price: float = None,
    beds: int = None,
    is_featured: bool = None,
    is_verified: bool = None
):
    query = db.query(models.Property)
    
    if purpose and purpose.lower() != "any":
        query = query.filter(models.Property.purpose.ilike(purpose))
    if property_type and property_type.lower() != "any type" and property_type.lower() != "any":
        query = query.filter(models.Property.property_type.ilike(property_type))
    if location:
        query = query.filter(models.Property.location.ilike(f"%{location}%"))
    if min_price is not None:
        query = query.filter(models.Property.price >= min_price)
    if max_price is not None:
        query = query.filter(models.Property.price <= max_price)
    if beds is not None and beds > 0:
        query = query.filter(models.Property.beds == beds)
    if is_featured is not None:
        query = query.filter(models.Property.is_featured == is_featured)
    if is_verified is not None:
        query = query.filter(models.Property.is_verified == is_verified)
        
    return query.order_by(models.Property.created_at.desc()).offset(skip).limit(limit).all()

def create_property(db: Session, property: schemas.PropertyCreate):
    db_prop = models.Property(
        title=property.title,
        price=property.price,
        location=property.location,
        property_type=property.property_type,
        beds=property.beds,
        baths=property.baths,
        area=property.area,
        purpose=property.purpose,
        image_url=property.image_url,
        description=property.description,
        owner_name=property.owner_name,
        owner_phone=property.owner_phone,
        is_verified=property.is_verified,
        is_featured=property.is_featured
    )
    db.add(db_prop)
    db.commit()
    db.refresh(db_prop)
    return db_prop

def update_property_status(db: Session, property_id: int, is_verified: bool = None, is_featured: bool = None):
    db_prop = get_property(db, property_id)
    if db_prop:
        if is_verified is not None:
            db_prop.is_verified = is_verified
        if is_featured is not None:
            db_prop.is_featured = is_featured
        db.commit()
        db.refresh(db_prop)
    return db_prop

def delete_property(db: Session, property_id: int):
    db_prop = get_property(db, property_id)
    if db_prop:
        db.delete(db_prop)
        db.commit()
        return True
    return False


# Inquiry CRUD
def create_inquiry(db: Session, inquiry: schemas.InquiryCreate):
    db_inquiry = models.Inquiry(
        property_id=inquiry.property_id,
        client_name=inquiry.client_name,
        client_email=inquiry.client_email,
        client_phone=inquiry.client_phone,
        message=inquiry.message
    )
    db.add(db_inquiry)
    db.commit()
    db.refresh(db_inquiry)
    return db_inquiry

def get_inquiries(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Inquiry).order_by(models.Inquiry.created_at.desc()).offset(skip).limit(limit).all()

def delete_inquiry(db: Session, inquiry_id: int):
    db_inquiry = db.query(models.Inquiry).filter(models.Inquiry.id == inquiry_id).first()
    if db_inquiry:
        db.delete(db_inquiry)
        db.commit()
        return True
    return False


# Consultation CRUD
def create_consultation(db: Session, consultation: schemas.ConsultationCreate):
    db_consultation = models.Consultation(
        client_name=consultation.client_name,
        client_email=consultation.client_email,
        client_phone=consultation.client_phone,
        service_type=consultation.service_type,
        message=consultation.message,
        preferred_date=consultation.preferred_date
    )
    db.add(db_consultation)
    db.commit()
    db.refresh(db_consultation)
    return db_consultation

def get_consultations(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Consultation).order_by(models.Consultation.created_at.desc()).offset(skip).limit(limit).all()

def update_consultation_status(db: Session, consultation_id: int, status: str):
    db_consultation = db.query(models.Consultation).filter(models.Consultation.id == consultation_id).first()
    if db_consultation:
        db_consultation.status = status
        db.commit()
        db.refresh(db_consultation)
    return db_consultation

def delete_consultation(db: Session, consultation_id: int):
    db_consultation = db.query(models.Consultation).filter(models.Consultation.id == consultation_id).first()
    if db_consultation:
        db.delete(db_consultation)
        db.commit()
        return True
    return False
