import os
import sys

def verify_codebase():
    print("[*] Starting validation tests on Al Fazal Din codebase...")
    
    # 1. Check all required files exist
    required_files = [
        "requirements.txt",
        "database.py",
        "models.py",
        "schemas.py",
        "crud.py",
        "main.py",
        "run.py",
        "templates/base.html",
        "templates/index.html",
        "templates/properties.html",
        "templates/property_detail.html",
        "templates/legal.html",
        "templates/add_property.html",
        "templates/admin.html"
    ]
    
    missing_files = []
    for filename in required_files:
        if not os.path.exists(filename):
            missing_files.append(filename)
            
    if missing_files:
        print(f"[-] Missing files: {missing_files}")
        sys.exit(1)
    else:
        print("[+] All required files exist.")
        
    # 2. Syntax check files
    files_to_check = [
        "database.py",
        "models.py",
        "schemas.py",
        "crud.py",
        "main.py",
        "run.py"
    ]
    
    for filename in files_to_check:
        try:
            with open(filename, "r", encoding="utf-8") as f:
                source = f.read()
            compile(source, filename, "exec")
            print(f"[+] Syntax OK: {filename}")
        except Exception as e:
            print(f"[-] Syntax Error in {filename}: {e}")
            sys.exit(1)
            
    # 3. Test SQLite DB creation & CRUD operations locally (offline)
    print("[*] Testing local SQLite database session & CRUD operations...")
    try:
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        import models, crud, schemas
        
        # Use in-memory SQLite for testing to avoid affecting development DB
        TEST_DATABASE_URL = "sqlite:///:memory:"
        engine = create_engine(TEST_DATABASE_URL)
        models.Base.metadata.create_all(bind=engine)
        
        TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = TestingSessionLocal()
        
        # Test Property creation
        prop_in = schemas.PropertyCreate(
            title="Test Property",
            price=15000000,
            location="Test Location",
            property_type="Houses",
            beds=3,
            baths=3,
            area=1800,
            purpose="Buy",
            image_url="http://example.com/image.jpg",
            description="Test Description",
            owner_name="Test Owner",
            owner_phone="0300-0000000",
            is_verified=False,
            is_featured=False
        )
        
        db_prop = crud.create_property(db, prop_in)
        assert db_prop.id is not None
        assert db_prop.title == "Test Property"
        print("[+] Database property creation verification: SUCCESS")
        
        # Test Property query
        queried_props = crud.get_properties(db)
        assert len(queried_props) == 1
        assert queried_props[0].id == db_prop.id
        print("[+] Database property query verification: SUCCESS")
        
        # Test Property verification toggle
        updated_prop = crud.update_property_status(db, db_prop.id, is_verified=True, is_featured=True)
        assert updated_prop.is_verified is True
        assert updated_prop.is_featured is True
        print("[+] Database property update verification: SUCCESS")
        
        # Test Property deletion
        deleted = crud.delete_property(db, db_prop.id)
        assert deleted is True
        assert len(crud.get_properties(db)) == 0
        print("[+] Database property deletion verification: SUCCESS")
        
        # Test Consultation creation
        consult_in = schemas.ConsultationCreate(
            client_name="Test Client",
            client_email="test@example.com",
            client_phone="0300-1111111",
            service_type="Stamp Paper",
            message="Test Message",
            preferred_date="2026-08-01"
        )
        db_c = crud.create_consultation(db, consult_in)
        assert db_c.id is not None
        assert db_c.status == "Pending"
        print("[+] Database consultation creation verification: SUCCESS")
        
        db.close()
        print("[+] All database backend logic tests passed successfully!")
        
    except Exception as e:
        print(f"[-] Database logic test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
        
    print("[+] CODEBASE VERIFICATION AND TESTING COMPLETED SUCCESSFULLY!")

if __name__ == "__main__":
    verify_codebase()
