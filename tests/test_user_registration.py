"""
Unit tests for User Registration functionality
Tests if user registration works and data is saved to database
"""
import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.database import Base, get_db
from app.main import app
from app.models.user import User
from app.models.customer import Customer
from app.services.auth_service import create_user, get_user_by_email
from app.services.password_service import hash_password, verify_password, is_password_strong

# Test database (in-memory SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_subscription_saas.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    """Override database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)

class TestUserRegistration:
    """Test User Registration"""
    
    def test_user_registration_success(self, client, db_session):
        """Test successful user registration"""
        # Register a new user
        response = client.post(
            "/api/auth/register",
            json={
                "email": "test@example.com",
                "password": "Test123456",
                "confirm_password": "Test123456",
                "full_name": "Test User",
                "role": "customer"
            }
        )
        
        # Assert response
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"
        assert data["role"] == "customer"
        assert data["is_active"] == True
        assert "id" in data
        assert "created_at" in data
        
        # Verify user exists in database
        user = db_session.query(User).filter(User.email == "test@example.com").first()
        assert user is not None
        assert user.email == "test@example.com"
        assert user.full_name == "Test User"
        assert user.role == "customer"
        assert user.is_active == True
        assert user.password_hash is not None
        assert user.password_hash != "Test123456"  # Password should be hashed
    
    def test_user_registration_password_hash(self, client, db_session):
        """Test that password is properly hashed"""
        password = "MySecurePass123"
        
        response = client.post(
            "/api/auth/register",
            json={
                "email": "hash@example.com",
                "password": password,
                "confirm_password": password,
                "full_name": "Hash Test"
            }
        )
        
        assert response.status_code == 200
        
        # Check password is hashed
        user = db_session.query(User).filter(User.email == "hash@example.com").first()
        assert user is not None
        assert user.password_hash != password
        assert user.password_hash.startswith("$2b$")  # bcrypt hash format
        
        # Verify password can be verified
        from app.services.password_service import verify_password
        assert verify_password(password, user.password_hash) == True
    
    def test_user_registration_duplicate_email(self, client, db_session):
        """Test registration with duplicate email fails"""
        # Register first user
        response1 = client.post(
            "/api/auth/register",
            json={
                "email": "duplicate@example.com",
                "password": "Test123456",
                "confirm_password": "Test123456"
            }
        )
        assert response1.status_code == 200
        
        # Try to register with same email
        response2 = client.post(
            "/api/auth/register",
            json={
                "email": "duplicate@example.com",
                "password": "Test123456",
                "confirm_password": "Test123456"
            }
        )
        assert response2.status_code == 400
        assert "already registered" in response2.json()["detail"].lower()
    
    def test_user_registration_password_mismatch(self, client):
        """Test registration with mismatched passwords"""
        response = client.post(
            "/api/auth/register",
            json={
                "email": "mismatch@example.com",
                "password": "Test123456",
                "confirm_password": "Different123"
            }
        )
        assert response.status_code == 400
        assert "passwords do not match" in response.json()["detail"].lower()
    
    def test_user_registration_weak_password(self, client):
        """Test registration with weak password"""
        # Too short
        response1 = client.post(
            "/api/auth/register",
            json={
                "email": "weak1@example.com",
                "password": "Short1",
                "confirm_password": "Short1"
            }
        )
        assert response1.status_code == 400
        assert "8 characters" in response1.json()["detail"].lower()
        
        # No number
        response2 = client.post(
            "/api/auth/register",
            json={
                "email": "weak2@example.com",
                "password": "NoNumber",
                "confirm_password": "NoNumber"
            }
        )
        assert response2.status_code == 400
        assert "number" in response2.json()["detail"].lower()
        
        # No letter
        response3 = client.post(
            "/api/auth/register",
            json={
                "email": "weak3@example.com",
                "password": "12345678",
                "confirm_password": "12345678"
            }
        )
        assert response3.status_code == 400
        assert "letter" in response3.json()["detail"].lower()
    
    def test_user_registration_with_customer_link(self, client, db_session):
        """Test user registration with customer linking"""
        # Create a customer first
        customer = Customer(
            name="Test Customer",
            email="customer@example.com",
            phone="1234567890",
            is_active=True
        )
        db_session.add(customer)
        db_session.commit()
        db_session.refresh(customer)
        
        # Register user with same email (should auto-link)
        response = client.post(
            "/api/auth/register",
            json={
                "email": "customer@example.com",
                "password": "Test123456",
                "confirm_password": "Test123456",
                "full_name": "Linked User"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify user is linked to customer
        user = db_session.query(User).filter(User.email == "customer@example.com").first()
        assert user is not None
        assert user.customer_id == customer.id
    
    def test_user_registration_default_role(self, client, db_session):
        """Test that default role is 'customer'"""
        response = client.post(
            "/api/auth/register",
            json={
                "email": "default@example.com",
                "password": "Test123456",
                "confirm_password": "Test123456"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["role"] == "customer"
        
        user = db_session.query(User).filter(User.email == "default@example.com").first()
        assert user.role == "customer"
    
    def test_user_registration_timestamps(self, client, db_session):
        """Test that created_at and updated_at are set"""
        response = client.post(
            "/api/auth/register",
            json={
                "email": "timestamp@example.com",
                "password": "Test123456",
                "confirm_password": "Test123456"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "created_at" in data
        assert "updated_at" in data
        
        user = db_session.query(User).filter(User.email == "timestamp@example.com").first()
        assert user.created_at is not None
        assert user.updated_at is not None

class TestPasswordService:
    """Test Password Service Functions"""
    
    def test_hash_password(self):
        """Test password hashing"""
        password = "MyPassword123"
        hashed = hash_password(password)
        
        assert hashed != password
        assert hashed.startswith("$2b$")
        assert len(hashed) > 50
    
    def test_verify_password(self):
        """Test password verification"""
        password = "MyPassword123"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) == True
        assert verify_password("WrongPassword", hashed) == False
    
    def test_is_password_strong(self):
        """Test password strength validation"""
        # Strong password
        is_strong, msg = is_password_strong("StrongPass123")
        assert is_strong == True
        
        # Too short
        is_strong, msg = is_password_strong("Short1")
        assert is_strong == False
        assert "8 characters" in msg.lower()
        
        # No number
        is_strong, msg = is_password_strong("NoNumberHere")
        assert is_strong == False
        assert "number" in msg.lower()
        
        # No letter
        is_strong, msg = is_password_strong("12345678")
        assert is_strong == False
        assert "letter" in msg.lower()

class TestAuthService:
    """Test Authentication Service Functions"""
    
    def test_create_user(self, db_session):
        """Test create_user function"""
        user = create_user(
            db=db_session,
            email="service@example.com",
            password="Test123456",
            full_name="Service Test",
            role="customer"
        )
        
        assert user is not None
        assert user.email == "service@example.com"
        assert user.full_name == "Service Test"
        assert user.role == "customer"
        assert user.is_active == True
        assert user.password_hash is not None
        
        # Verify in database
        db_user = db_session.query(User).filter(User.id == user.id).first()
        assert db_user is not None
        assert db_user.email == user.email
    
    def test_get_user_by_email(self, db_session):
        """Test get_user_by_email function"""
        # Create user
        user = create_user(
            db=db_session,
            email="getbyemail@example.com",
            password="Test123456"
        )
        
        # Get user by email
        found_user = get_user_by_email(db_session, "getbyemail@example.com")
        assert found_user is not None
        assert found_user.email == "getbyemail@example.com"
        assert found_user.id == user.id
        
        # Non-existent email
        not_found = get_user_by_email(db_session, "nonexistent@example.com")
        assert not_found is None

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

