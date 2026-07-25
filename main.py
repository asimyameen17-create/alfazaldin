import os
import shutil
import uuid
from fastapi import FastAPI, Depends, Request, Form, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import Optional, List

import database, models, schemas, crud

# Initialize Database tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Al Fazal Din | Premium Real Estate & Legal Services")

# Ensure static directories exist
os.makedirs("static/uploads", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

# Seed database with sample data if it's empty
def seed_data(db: Session):
    if len(crud.get_properties(db)) == 0:
        sample_properties = [
            schemas.PropertyCreate(
                title="5 Marla Modern Luxury Villa",
                price=45000000, # PKR 45M
                location="Phase 8, Bahria Town, Islamabad",
                property_type="Houses",
                beds=4,
                baths=5,
                area=2250,
                purpose="Buy",
                image_url="https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=800&q=80",
                description="This modern 5-marla villa features architectural greatness with open spaces, high-end marble flooring, Italian style kitchen, and floor-to-ceiling windows. Located in the highly secure and premium Phase 8 Bahria Town, Islamabad.",
                owner_name="Chaudhry Fazal Din",
                owner_phone="0300-1234567",
                is_verified=True,
                is_featured=True
            ),
            schemas.PropertyCreate(
                title="10 Marla Prime Commercial Plot",
                price=125000000, # PKR 125M
                location="Main Boulevard, Gulberg, Lahore",
                property_type="Plots/Land",
                beds=0,
                baths=0,
                area=4500,
                purpose="Buy",
                image_url="https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=800&q=80",
                description="Commercial corner plot with double road access on Main Boulevard Gulberg, Lahore. Perfect for building a premium commercial plaza, office spaces, or a corporate showroom. Complete registry and clean legal mutation history.",
                owner_name="Zafar Iqbal",
                owner_phone="0321-7654321",
                is_verified=True,
                is_featured=True
            ),
            schemas.PropertyCreate(
                title="Luxury Penthouse Apartment",
                price=185000, # PKR 185k/mo
                location="The Centaurus, Blue Area, Islamabad",
                property_type="Apartments",
                beds=3,
                baths=3,
                area=3200,
                purpose="Rent",
                image_url="https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=800&q=80",
                description="Premium penthouse apartment overlooking the breathtaking Margalla Hills and Islamabad city skyline. Includes access to Centaurus mall, dedicated parking spaces, swimming pool, sauna, and 24/7 high-grade security.",
                owner_name="Faisal Mahmood",
                owner_phone="0333-5551212",
                is_verified=True,
                is_featured=True
            ),
            schemas.PropertyCreate(
                title="Executive Office Space",
                price=320000, # PKR 320k/mo
                location="DHA Phase 6, Karachi",
                property_type="Commercial",
                beds=0,
                baths=2,
                area=1800,
                purpose="Rent",
                image_url="https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=800&q=80",
                description="Fully furnished, modern corporate office layout in DHA Phase 6. Complete with meeting rooms, private executive cabins, open desk workstation space, server room, and kitchen pantry.",
                owner_name="Al Fazal Din Associates",
                owner_phone="0300-8889999",
                is_verified=False,
                is_featured=False
            ),
            schemas.PropertyCreate(
                title="1 Kanal Residential Plot",
                price=35000000, # PKR 35M
                location="DHA Phase 9 Prism, Lahore",
                property_type="Plots/Land",
                beds=0,
                baths=0,
                area=9000,
                purpose="Buy",
                image_url="https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=800&q=80",
                description="Prime 1 kanal residential plot in Block R, DHA Phase 9 Prism, Lahore. Close to the sector mosque, park, and commercial market area. Excellent investment potential with rapid development in progress.",
                owner_name="Kamran Khan",
                owner_phone="0312-9998888",
                is_verified=False,
                is_featured=False
            )
        ]
        for prop in sample_properties:
            crud.create_property(db, prop)
            
        # Seed consultations
        crud.create_consultation(db, schemas.ConsultationCreate(
            client_name="Muhammad Ali",
            client_email="ali@example.com",
            client_phone="0345-1112223",
            service_type="Stamp Paper",
            message="Need PKR 100 Non-Judicial stamp paper for house tenancy agreement",
            preferred_date="2026-07-25"
        ))
        crud.create_consultation(db, schemas.ConsultationCreate(
            client_name="Ayesha Siddiqui",
            client_email="ayesha@example.com",
            client_phone="0321-4445556",
            service_type="Deed Drafting",
            message="Require drafting of Power of Attorney for property sale in Lahore",
            preferred_date="2026-07-28"
        ))

# Startup event to seed db
@app.on_event("startup")
def startup_event():
    db = next(database.get_db())
    seed_data(db)

# HTML PAGE ROUTES
@app.get("/", response_class=HTMLResponse)
def read_home(request: Request, db: Session = Depends(database.get_db)):
    featured = crud.get_properties(db, limit=3, is_featured=True)
    return templates.TemplateResponse("index.html", {"request": request, "properties": featured})

@app.get("/properties", response_class=HTMLResponse)
def search_properties(
    request: Request,
    location: Optional[str] = None,
    property_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    beds: Optional[int] = None,
    purpose: Optional[str] = None,
    db: Session = Depends(database.get_db)
):
    properties = crud.get_properties(
        db,
        location=location,
        property_type=property_type,
        min_price=min_price,
        max_price=max_price,
        beds=beds,
        purpose=purpose
    )
    return templates.TemplateResponse("properties.html", {
        "request": request,
        "properties": properties,
        "filters": {
            "location": location or "",
            "property_type": property_type or "Any Type",
            "min_price": min_price or "",
            "max_price": max_price or "",
            "beds": beds or 0,
            "purpose": purpose or "Buy"
        }
    })

@app.get("/properties/{property_id}", response_class=HTMLResponse)
def property_detail(request: Request, property_id: int, db: Session = Depends(database.get_db)):
    prop = crud.get_property(db, property_id)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    # Get similar listings
    similar = crud.get_properties(db, limit=3, property_type=prop.property_type, purpose=prop.purpose)
    similar = [p for p in similar if p.id != prop.id]
    
    return templates.TemplateResponse("property_detail.html", {
        "request": request,
        "property": prop,
        "similar_properties": similar[:2]
    })

@app.get("/legal", response_class=HTMLResponse)
def legal_services(request: Request):
    return templates.TemplateResponse("legal.html", {"request": request})

@app.get("/add-property", response_class=HTMLResponse)
def add_property_page(request: Request):
    return templates.TemplateResponse("add_property.html", {"request": request})

@app.get("/admin", response_class=HTMLResponse)
def admin_dashboard(request: Request, db: Session = Depends(database.get_db)):
    properties = crud.get_properties(db, limit=100)
    inquiries = crud.get_inquiries(db)
    consultations = crud.get_consultations(db)
    
    # Calculate stats
    total_listings = len(properties)
    verified_listings = sum(1 for p in properties if p.is_verified)
    total_inquiries = len(inquiries)
    pending_consultations = sum(1 for c in consultations if c.status == "Pending")
    
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "properties": properties,
        "inquiries": inquiries,
        "consultations": consultations,
        "stats": {
            "total_listings": total_listings,
            "verified_listings": verified_listings,
            "total_inquiries": total_inquiries,
            "pending_consultations": pending_consultations
        }
    })

# API ENDPOINTS
@app.post("/api/properties")
async def create_property_api(
    title: str = Form(...),
    price: float = Form(...),
    location: str = Form(...),
    property_type: str = Form(...),
    beds: Optional[int] = Form(None),
    baths: Optional[int] = Form(None),
    area: int = Form(...),
    purpose: str = Form(...),
    description: Optional[str] = Form(None),
    owner_name: str = Form(...),
    owner_phone: str = Form(...),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(database.get_db)
):
    image_url = None
    if image and image.filename:
        # Generate clean unique filename
        ext = os.path.splitext(image.filename)[1]
        filename = f"{uuid.uuid4()}{ext}"
        filepath = os.path.join("static/uploads", filename)
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)
        image_url = f"/static/uploads/{filename}"
    else:
        # Default fallback image based on type
        if property_type == "Houses":
            image_url = "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=800&q=80"
        elif property_type == "Apartments":
            image_url = "https://images.unsplash.com/photo-1545324418-cc1a3fa10c00?auto=format&fit=crop&w=800&q=80"
        elif property_type == "Plots/Land":
            image_url = "https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=800&q=80"
        else:
            image_url = "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=800&q=80"

    prop_in = schemas.PropertyCreate(
        title=title,
        price=price,
        location=location,
        property_type=property_type,
        beds=beds or 0,
        baths=baths or 0,
        area=area,
        purpose=purpose,
        image_url=image_url,
        description=description,
        owner_name=owner_name,
        owner_phone=owner_phone,
        is_verified=False, # Newly submitted is not verified
        is_featured=False
    )
    crud.create_property(db, prop_in)
    return RedirectResponse(url="/properties?status=success", status_code=303)

@app.post("/api/inquiries")
async def create_inquiry_api(
    property_id: int = Form(...),
    client_name: str = Form(...),
    client_email: str = Form(...),
    client_phone: str = Form(...),
    message: str = Form(...),
    db: Session = Depends(database.get_db)
):
    inquiry_in = schemas.InquiryCreate(
        property_id=property_id,
        client_name=client_name,
        client_email=client_email,
        client_phone=client_phone,
        message=message
    )
    crud.create_inquiry(db, inquiry_in)
    return RedirectResponse(url=f"/properties/{property_id}?inquiry_status=success", status_code=303)

@app.post("/api/consultations")
async def create_consultation_api(
    client_name: str = Form(...),
    client_email: str = Form(...),
    client_phone: str = Form(...),
    service_type: str = Form(...),
    message: Optional[str] = Form(""),
    preferred_date: str = Form(...),
    db: Session = Depends(database.get_db)
):
    consultation_in = schemas.ConsultationCreate(
        client_name=client_name,
        client_email=client_email,
        client_phone=client_phone,
        service_type=service_type,
        message=message,
        preferred_date=preferred_date
    )
    crud.create_consultation(db, consultation_in)
    return RedirectResponse(url="/legal?status=success", status_code=303)

# ADMIN API ACTIONS
@app.post("/api/admin/properties/{property_id}/verify")
def toggle_property_verification(property_id: int, verified: bool, db: Session = Depends(database.get_db)):
    prop = crud.update_property_status(db, property_id, is_verified=verified)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    return {"status": "success", "is_verified": prop.is_verified}

@app.post("/api/admin/properties/{property_id}/feature")
def toggle_property_featured(property_id: int, featured: bool, db: Session = Depends(database.get_db)):
    prop = crud.update_property_status(db, property_id, is_featured=featured)
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    return {"status": "success", "is_featured": prop.is_featured}

@app.delete("/api/admin/properties/{property_id}")
def delete_property_api(property_id: int, db: Session = Depends(database.get_db)):
    success = crud.delete_property(db, property_id)
    if not success:
        raise HTTPException(status_code=404, detail="Property not found")
    return {"status": "success"}

@app.post("/api/admin/consultations/{consultation_id}/status")
def update_consultation_status_api(consultation_id: int, status: str, db: Session = Depends(database.get_db)):
    consultation = crud.update_consultation_status(db, consultation_id, status)
    if not consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")
    return {"status": "success", "new_status": consultation.status}

@app.delete("/api/admin/consultations/{consultation_id}")
def delete_consultation_api(consultation_id: int, db: Session = Depends(database.get_db)):
    success = crud.delete_consultation(db, consultation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Consultation not found")
    return {"status": "success"}

@app.delete("/api/admin/inquiries/{inquiry_id}")
def delete_inquiry_api(inquiry_id: int, db: Session = Depends(database.get_db)):
    success = crud.delete_inquiry(db, inquiry_id)
    if not success:
        raise HTTPException(status_code=404, detail="Inquiry not found")
    return {"status": "success"}
