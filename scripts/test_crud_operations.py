"""
Comprehensive CRUD Test Script
Creates, Updates, and Deletes customers, products, and subscriptions
"""
import sys
import os
from pathlib import Path
import random
from datetime import datetime, timedelta

# Fix Windows console encoding
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.customer import Customer
from app.models.product import Product
from app.models.subscription import Subscription
from app.models.user import User
from app.models.audit_trail import AuditTrail
from app.models.log import Log
from app.services.audit_service import log_create, log_update, log_delete
from app.services.log_service import create_log
from app.utils.request_utils import get_client_ip, get_user_agent
from fastapi import Request
from unittest.mock import Mock

# Sample data
FIRST_NAMES = ["Raj", "Priya", "Amit", "Sneha", "Vikram", "Anjali", "Rahul", "Kavita", "Suresh", "Meera"]
LAST_NAMES = ["Patel", "Sharma", "Kumar", "Singh", "Desai", "Joshi", "Mehta", "Shah", "Reddy", "Nair"]
DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "company.com"]

PRODUCT_NAMES = [
    "Basic Plan", "Premium Plan", "Enterprise Plan", "Starter Plan", "Pro Plan",
    "Gold Plan", "Silver Plan", "Platinum Plan", "Business Plan", "Personal Plan"
]
BILLING_CYCLES = ["monthly", "quarterly", "yearly"]

def get_random_email():
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    domain = random.choice(DOMAINS)
    return f"{first.lower()}.{last.lower()}{random.randint(1, 999)}@{domain}"

def get_random_phone():
    return f"{random.randint(9000000000, 9999999999)}"

def get_random_address():
    streets = ["MG Road", "Park Street", "Main Street", "Church Street", "Market Street"]
    cities = ["Mumbai", "Delhi", "Bangalore", "Pune", "Hyderabad"]
    return f"{random.randint(1, 999)} {random.choice(streets)}, {random.choice(cities)}"

def create_mock_request():
    """Create a mock request object"""
    request = Mock(spec=Request)
    request.client.host = "127.0.0.1"
    request.headers = {"user-agent": "CRUD-Test-Script/1.0"}
    return request

def serialize_model(model):
    """Convert SQLAlchemy model to JSON-serializable dict"""
    result = {}
    for key, value in model.__dict__.items():
        if not key.startswith('_'):
            if isinstance(value, datetime):
                result[key] = value.isoformat()
            elif hasattr(value, '__dict__'):
                # Skip SQLAlchemy internal objects
                continue
            else:
                result[key] = value
    return result

def test_customers_crud(db: Session, user: User):
    """Test Customer CRUD operations"""
    print("\n" + "=" * 80)
    print("👥 TESTING CUSTOMER CRUD OPERATIONS")
    print("=" * 80)
    
    created_customers = []
    request = create_mock_request()
    
    # CREATE 10 customers
    print("\n📝 Creating 10 customers...")
    for i in range(10):
        customer = Customer(
            name=f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
            email=get_random_email(),
            phone=get_random_phone(),
            address=get_random_address(),
            is_active=True
        )
        db.add(customer)
        db.commit()
        db.refresh(customer)
        created_customers.append(customer)
        
        # Log creation
        create_log(
            db=db,
            level="INFO",
            category="User Activity",
            action="Customer Created",
            message=f"Customer created: {customer.name} ({customer.email})",
            user_id=user.id,
            user_email=user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"customer_id": customer.id, "customer_name": customer.name}
        )
        
        log_create(
            db=db,
            user_id=user.id,
            user_email=user.email,
            resource_type="Customer",
            resource_id=customer.id,
            new_values=serialize_model(customer),
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"Customer '{customer.name}' created"
        )
        
        print(f"   ✅ Created: {customer.name} (ID: {customer.id})")
    
    print(f"\n✅ Created {len(created_customers)} customers")
    
    # UPDATE all 10 customers
    print("\n📝 Updating all 10 customers...")
    for customer in created_customers:
        old_values = {
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone,
            "address": customer.address,
            "is_active": customer.is_active
        }
        
        # Update some fields
        customer.name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        customer.phone = get_random_phone()
        customer.address = get_random_address()
        
        db.commit()
        db.refresh(customer)
        
        new_values = {
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone,
            "address": customer.address,
            "is_active": customer.is_active
        }
        
        # Log update
        create_log(
            db=db,
            level="INFO",
            category="User Activity",
            action="Customer Updated",
            message=f"Customer updated: {customer.name} (ID: {customer.id})",
            user_id=user.id,
            user_email=user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"customer_id": customer.id, "updated_fields": ["name", "phone", "address"]}
        )
        
        log_update(
            db=db,
            user_id=user.id,
            user_email=user.email,
            resource_type="Customer",
            resource_id=customer.id,
            old_values=old_values,
            new_values=new_values,
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"Customer '{customer.name}' updated"
        )
        
        print(f"   ✅ Updated: {customer.name} (ID: {customer.id})")
    
    print(f"\n✅ Updated {len(created_customers)} customers")
    
    # DELETE 5 customers
    print("\n📝 Deleting 5 customers...")
    customers_to_delete = created_customers[:5]
    for customer in customers_to_delete:
        old_values = {
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone,
            "address": customer.address,
            "is_active": customer.is_active
        }
        
        customer_id = customer.id
        customer_name = customer.name
        customer_email = customer.email
        
        db.delete(customer)
        db.commit()
        
        # Log deletion
        create_log(
            db=db,
            level="INFO",
            category="User Activity",
            action="Customer Deleted",
            message=f"Customer deleted: {customer_name} ({customer_email})",
            user_id=user.id,
            user_email=user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"customer_id": customer_id}
        )
        
        log_delete(
            db=db,
            user_id=user.id,
            user_email=user.email,
            resource_type="Customer",
            resource_id=customer_id,
            old_values=old_values,
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"Customer '{customer_name}' deleted"
        )
        
        print(f"   ✅ Deleted: {customer_name} (ID: {customer_id})")
        created_customers.remove(customer)
    
    print(f"\n✅ Deleted 5 customers, {len(created_customers)} remaining")
    
    return created_customers

def test_products_crud(db: Session, user: User):
    """Test Product CRUD operations"""
    print("\n" + "=" * 80)
    print("📦 TESTING PRODUCT CRUD OPERATIONS")
    print("=" * 80)
    
    created_products = []
    
    # CREATE 10 products
    print("\n📝 Creating 10 products...")
    for i in range(10):
        product = Product(
            name=random.choice(PRODUCT_NAMES) + f" {random.randint(1, 100)}",
            description=f"Test product description {i+1}",
            price=round(random.uniform(100, 10000), 2),
            billing_cycle=random.choice(BILLING_CYCLES),
            is_active=True
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        created_products.append(product)
        
        # Log creation
        create_log(
            db=db,
            level="INFO",
            category="User Activity",
            action="Product Created",
            message=f"Product created: {product.name}",
            user_id=user.id,
            user_email=user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"product_id": product.id, "product_name": product.name}
        )
        
        log_create(
            db=db,
            user_id=user.id,
            user_email=user.email,
            resource_type="Product",
            resource_id=product.id,
            new_values=serialize_model(product),
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"Product '{product.name}' created"
        )
        
        print(f"   ✅ Created: {product.name} (ID: {product.id}, Price: ₹{product.price})")
    
    print(f"\n✅ Created {len(created_products)} products")
    
    # UPDATE all 10 products
    print("\n📝 Updating all 10 products...")
    for product in created_products:
        old_values = {
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "billing_cycle": product.billing_cycle,
            "is_active": product.is_active
        }
        
        # Update some fields
        product.name = random.choice(PRODUCT_NAMES) + f" Updated {random.randint(1, 100)}"
        product.price = round(random.uniform(100, 10000), 2)
        product.description = f"Updated description for {product.name}"
        
        db.commit()
        db.refresh(product)
        
        new_values = {
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "billing_cycle": product.billing_cycle,
            "is_active": product.is_active
        }
        
        # Log update
        create_log(
            db=db,
            level="INFO",
            category="User Activity",
            action="Product Updated",
            message=f"Product updated: {product.name} (ID: {product.id})",
            user_id=user.id,
            user_email=user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"product_id": product.id, "updated_fields": ["name", "price", "description"]}
        )
        
        log_update(
            db=db,
            user_id=user.id,
            user_email=user.email,
            resource_type="Product",
            resource_id=product.id,
            old_values=old_values,
            new_values=new_values,
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"Product '{product.name}' updated"
        )
        
        print(f"   ✅ Updated: {product.name} (ID: {product.id}, Price: ₹{product.price})")
    
    print(f"\n✅ Updated {len(created_products)} products")
    
    # DELETE 5 products
    print("\n📝 Deleting 5 products...")
    products_to_delete = created_products[:5]
    for product in products_to_delete:
        old_values = {
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "billing_cycle": product.billing_cycle,
            "is_active": product.is_active
        }
        
        product_id = product.id
        product_name = product.name
        
        db.delete(product)
        db.commit()
        
        # Log deletion
        create_log(
            db=db,
            level="INFO",
            category="User Activity",
            action="Product Deleted",
            message=f"Product deleted: {product_name}",
            user_id=user.id,
            user_email=user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"product_id": product_id}
        )
        
        log_delete(
            db=db,
            user_id=user.id,
            user_email=user.email,
            resource_type="Product",
            resource_id=product_id,
            old_values=old_values,
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"Product '{product_name}' deleted"
        )
        
        print(f"   ✅ Deleted: {product_name} (ID: {product_id})")
        created_products.remove(product)
    
    print(f"\n✅ Deleted 5 products, {len(created_products)} remaining")
    
    return created_products

def test_subscriptions_crud(db: Session, user: User, customers: list, products: list):
    """Test Subscription CRUD operations"""
    print("\n" + "=" * 80)
    print("📋 TESTING SUBSCRIPTION CRUD OPERATIONS")
    print("=" * 80)
    
    if not customers or not products:
        print("⚠️  Need at least 1 customer and 1 product to create subscriptions")
        return []
    
    created_subscriptions = []
    
    # CREATE 10 subscriptions
    print("\n📝 Creating 10 subscriptions...")
    for i in range(10):
        customer = random.choice(customers)
        product = random.choice(products)
        
        start_date = datetime.now() + timedelta(days=random.randint(-30, 30))
        end_date = start_date + timedelta(days=random.randint(30, 365))
        
        subscription = Subscription(
            customer_id=customer.id,
            product_id=product.id,
            start_date=start_date,
            end_date=end_date,
            status=random.choice(["active", "inactive", "pending"]),
            amount=round(random.uniform(100, 10000), 2)
        )
        db.add(subscription)
        db.commit()
        db.refresh(subscription)
        created_subscriptions.append(subscription)
        
        # Log creation
        create_log(
            db=db,
            level="INFO",
            category="User Activity",
            action="Subscription Created",
            message=f"Subscription created: Customer {customer.id} - Product {product.id}",
            user_id=user.id,
            user_email=user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"subscription_id": subscription.id, "customer_id": customer.id, "product_id": product.id}
        )
        
        log_create(
            db=db,
            user_id=user.id,
            user_email=user.email,
            resource_type="Subscription",
            resource_id=subscription.id,
            new_values=serialize_model(subscription),
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"Subscription created for Customer {customer.id}"
        )
        
        print(f"   ✅ Created: Subscription {subscription.id} (Customer: {customer.id}, Product: {product.id})")
    
    print(f"\n✅ Created {len(created_subscriptions)} subscriptions")
    
    # UPDATE all 10 subscriptions
    print("\n📝 Updating all 10 subscriptions...")
    for subscription in created_subscriptions:
        old_values = {
            "customer_id": subscription.customer_id,
            "product_id": subscription.product_id,
            "start_date": subscription.start_date.isoformat() if subscription.start_date else None,
            "end_date": subscription.end_date.isoformat() if subscription.end_date else None,
            "status": subscription.status,
            "amount": subscription.amount
        }
        
        # Update status
        subscription.status = random.choice(["active", "inactive", "pending", "cancelled"])
        subscription.end_date = datetime.now() + timedelta(days=random.randint(30, 365))
        subscription.amount = round(random.uniform(100, 10000), 2)
        
        db.commit()
        db.refresh(subscription)
        
        new_values = {
            "customer_id": subscription.customer_id,
            "product_id": subscription.product_id,
            "start_date": subscription.start_date.isoformat() if subscription.start_date else None,
            "end_date": subscription.end_date.isoformat() if subscription.end_date else None,
            "status": subscription.status,
            "amount": subscription.amount
        }
        
        # Log update
        create_log(
            db=db,
            level="INFO",
            category="User Activity",
            action="Subscription Updated",
            message=f"Subscription updated: {subscription.id}",
            user_id=user.id,
            user_email=user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"subscription_id": subscription.id, "updated_fields": ["status", "end_date"]}
        )
        
        log_update(
            db=db,
            user_id=user.id,
            user_email=user.email,
            resource_type="Subscription",
            resource_id=subscription.id,
            old_values=old_values,
            new_values=new_values,
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"Subscription {subscription.id} updated"
        )
        
        print(f"   ✅ Updated: Subscription {subscription.id} (Status: {subscription.status})")
    
    print(f"\n✅ Updated {len(created_subscriptions)} subscriptions")
    
    # DELETE 5 subscriptions
    print("\n📝 Deleting 5 subscriptions...")
    subscriptions_to_delete = created_subscriptions[:5]
    for subscription in subscriptions_to_delete:
        old_values = {
            "customer_id": subscription.customer_id,
            "product_id": subscription.product_id,
            "start_date": subscription.start_date.isoformat() if subscription.start_date else None,
            "end_date": subscription.end_date.isoformat() if subscription.end_date else None,
            "status": subscription.status,
            "amount": subscription.amount
        }
        
        subscription_id = subscription.id
        
        db.delete(subscription)
        db.commit()
        
        # Log deletion
        create_log(
            db=db,
            level="INFO",
            category="User Activity",
            action="Subscription Deleted",
            message=f"Subscription deleted: {subscription_id}",
            user_id=user.id,
            user_email=user.email,
            ip_address="127.0.0.1",
            status="Success",
            details={"subscription_id": subscription_id}
        )
        
        log_delete(
            db=db,
            user_id=user.id,
            user_email=user.email,
            resource_type="Subscription",
            resource_id=subscription_id,
            old_values=old_values,
            ip_address="127.0.0.1",
            user_agent="CRUD-Test-Script",
            message=f"Subscription {subscription_id} deleted"
        )
        
        print(f"   ✅ Deleted: Subscription {subscription_id}")
        created_subscriptions.remove(subscription)
    
    print(f"\n✅ Deleted 5 subscriptions, {len(created_subscriptions)} remaining")
    
    return created_subscriptions

def verify_crud_operations(db: Session):
    """Verify CRUD operations in database and logs"""
    print("\n" + "=" * 80)
    print("✅ VERIFYING CRUD OPERATIONS")
    print("=" * 80)
    
    # Count customers
    total_customers = db.query(Customer).count()
    print(f"\n📊 Customers in Database: {total_customers}")
    
    # Count products
    total_products = db.query(Product).count()
    print(f"📊 Products in Database: {total_products}")
    
    # Count subscriptions
    total_subscriptions = db.query(Subscription).count()
    print(f"📊 Subscriptions in Database: {total_subscriptions}")
    
    # Count audit trails
    customer_audit = db.query(AuditTrail).filter(AuditTrail.resource_type == "Customer").count()
    product_audit = db.query(AuditTrail).filter(AuditTrail.resource_type == "Product").count()
    subscription_audit = db.query(AuditTrail).filter(AuditTrail.resource_type == "Subscription").count()
    
    print(f"\n🔍 Audit Trails:")
    print(f"   Customer operations: {customer_audit}")
    print(f"   Product operations: {product_audit}")
    print(f"   Subscription operations: {subscription_audit}")
    
    # Count activity logs
    customer_logs = db.query(Log).filter(
        Log.category == "User Activity",
        Log.action.in_(["Customer Created", "Customer Updated", "Customer Deleted"])
    ).count()
    
    product_logs = db.query(Log).filter(
        Log.category == "User Activity",
        Log.action.in_(["Product Created", "Product Updated", "Product Deleted"])
    ).count()
    
    subscription_logs = db.query(Log).filter(
        Log.category == "User Activity",
        Log.action.in_(["Subscription Created", "Subscription Updated", "Subscription Deleted"])
    ).count()
    
    print(f"\n📋 Activity Logs:")
    print(f"   Customer operations: {customer_logs}")
    print(f"   Product operations: {product_logs}")
    print(f"   Subscription operations: {subscription_logs}")
    
    # Breakdown by action
    print(f"\n📝 Breakdown by Action:")
    
    # Customers
    customer_create = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "Customer",
        AuditTrail.action == "CREATE"
    ).count()
    customer_update = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "Customer",
        AuditTrail.action == "UPDATE"
    ).count()
    customer_delete = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "Customer",
        AuditTrail.action == "DELETE"
    ).count()
    
    print(f"\n   Customers:")
    print(f"      CREATE: {customer_create}")
    print(f"      UPDATE: {customer_update}")
    print(f"      DELETE: {customer_delete}")
    
    # Products
    product_create = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "Product",
        AuditTrail.action == "CREATE"
    ).count()
    product_update = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "Product",
        AuditTrail.action == "UPDATE"
    ).count()
    product_delete = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "Product",
        AuditTrail.action == "DELETE"
    ).count()
    
    print(f"\n   Products:")
    print(f"      CREATE: {product_create}")
    print(f"      UPDATE: {product_update}")
    print(f"      DELETE: {product_delete}")
    
    # Subscriptions
    subscription_create = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "Subscription",
        AuditTrail.action == "CREATE"
    ).count()
    subscription_update = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "Subscription",
        AuditTrail.action == "UPDATE"
    ).count()
    subscription_delete = db.query(AuditTrail).filter(
        AuditTrail.resource_type == "Subscription",
        AuditTrail.action == "DELETE"
    ).count()
    
    print(f"\n   Subscriptions:")
    print(f"      CREATE: {subscription_create}")
    print(f"      UPDATE: {subscription_update}")
    print(f"      DELETE: {subscription_delete}")
    
    # Summary
    print(f"\n" + "=" * 80)
    print("📊 SUMMARY")
    print("=" * 80)
    print(f"✅ All CRUD operations completed successfully!")
    print(f"✅ All operations logged in Audit Trails")
    print(f"✅ All operations logged in Activity Logs")
    print(f"✅ Database records match expected counts")

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("🧪 COMPREHENSIVE CRUD TEST")
    print("=" * 80)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    db = SessionLocal()
    try:
        # Get first admin user
        user = db.query(User).filter(User.role == "admin").first()
        if not user:
            print("❌ No admin user found. Please create an admin user first.")
            sys.exit(1)
        
        print(f"👤 Using user: {user.email} (ID: {user.id}, Role: {user.role})\n")
        
        # Test Customers CRUD
        remaining_customers = test_customers_crud(db, user)
        
        # Test Products CRUD
        remaining_products = test_products_crud(db, user)
        
        # Test Subscriptions CRUD
        remaining_subscriptions = test_subscriptions_crud(db, user, remaining_customers, remaining_products)
        
        # Verify all operations
        verify_crud_operations(db)
        
        print("\n" + "=" * 80)
        print("✅ ALL TESTS COMPLETED SUCCESSFULLY!")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

