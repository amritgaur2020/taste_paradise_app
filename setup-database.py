#!/usr/bin/env python3
import asyncio
import json
from datetime import datetime, timezone, timedelta
from motor.motor_asyncio import AsyncIOMotorClient
import uuid

# Database configuration
MONGO_URL = "mongodb://localhost:27017"
DB_NAME = "taste_paradise"

async def setup_database():
    print("🗄️ Setting up Taste Paradise Database...")
    
    # Connect to MongoDB
    try:
        client = AsyncIOMotorClient(MONGO_URL)
        db = client[DB_NAME]
        print(f"✅ Connected to MongoDB at {MONGO_URL}")
        print(f"📊 Using database: {DB_NAME}")
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        print("💡 Make sure MongoDB is running on localhost:27017")
        return
    
    # Clear existing data
    print("\n🧹 Clearing existing data...")
    await db.menu_items.delete_many({})
    await db.orders.delete_many({})
    await db.tables.delete_many({})
    await db.kots.delete_many({})
    
    # Sample menu items
    print("\n🍽️ Creating sample menu items...")
    menu_items = [
        {
            "id": str(uuid.uuid4()),
            "name": "Butter Chicken",
            "description": "Tender chicken in rich tomato and butter curry sauce",
            "price": 295.00,
            "category": "Main Course",
            "image_url": None,
            "is_available": True,
            "preparation_time": 25,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Paneer Tikka Masala",
            "description": "Grilled cottage cheese in spicy masala gravy",
            "price": 245.00,
            "category": "Main Course", 
            "image_url": None,
            "is_available": True,
            "preparation_time": 20,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Garlic Naan",
            "description": "Freshly baked bread with garlic and herbs",
            "price": 65.00,
            "category": "Breads",
            "image_url": None,
            "is_available": True,
            "preparation_time": 10,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Basmati Rice",
            "description": "Aromatic long-grain basmati rice",
            "price": 85.00,
            "category": "Rice",
            "image_url": None,
            "is_available": True,
            "preparation_time": 15,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Mango Lassi",
            "description": "Refreshing yogurt drink with fresh mango",
            "price": 85.00,
            "category": "Beverages",
            "image_url": None,
            "is_available": True,
            "preparation_time": 5,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Gulab Jamun",
            "description": "Traditional sweet dumplings in sugar syrup",
            "price": 120.00,
            "category": "Desserts",
            "image_url": None,
            "is_available": True,
            "preparation_time": 8,
            "created_at": datetime.now(timezone.utc)
        }
    ]
    
    await db.menu_items.insert_many(menu_items)
    print(f"✅ Created {len(menu_items)} menu items")
    
    # Sample tables
    print("\n🪑 Creating restaurant tables...")
    tables = [
        {
            "id": str(uuid.uuid4()),
            "table_number": "T1",
            "capacity": 4,
            "status": "available",
            "current_order_id": None,
            "position_x": 0,
            "position_y": 0,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "table_number": "T2", 
            "capacity": 4,
            "status": "available",
            "current_order_id": None,
            "position_x": 1,
            "position_y": 0,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "table_number": "T3",
            "capacity": 6,
            "status": "available", 
            "current_order_id": None,
            "position_x": 2,
            "position_y": 0,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "table_number": "T4",
            "capacity": 4,
            "status": "available",
            "current_order_id": None,
            "position_x": 3,
            "position_y": 0,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "table_number": "T5",
            "capacity": 2,
            "status": "available",
            "current_order_id": None,
            "position_x": 0,
            "position_y": 1,
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "table_number": "T6",
            "capacity": 2,
            "status": "available",
            "current_order_id": None,
            "position_x": 1,
            "position_y": 1,
            "created_at": datetime.now(timezone.utc)
        }
    ]
    
    await db.tables.insert_many(tables)
    print(f"✅ Created {len(tables)} restaurant tables")
    
    # Sample orders
    print("\n🛒 Creating sample orders...")
    butter_chicken = menu_items[0]
    naan = menu_items[2]
    lassi = menu_items[4]
    
    sample_orders = [
        {
            "id": str(uuid.uuid4()),
            "customer_name": "John Doe",
            "table_number": "T1",
            "items": [
                {
                    "menu_item_id": butter_chicken["id"],
                    "menu_item_name": butter_chicken["name"],
                    "quantity": 1,
                    "price": butter_chicken["price"],
                    "special_instructions": ""
                },
                {
                    "menu_item_id": naan["id"],
                    "menu_item_name": naan["name"],
                    "quantity": 2,
                    "price": naan["price"],
                    "special_instructions": ""
                }
            ],
            "total_amount": butter_chicken["price"] + (naan["price"] * 2),
            "status": "pending",
            "payment_status": "pending",
            "payment_method": None,
            "created_at": datetime.now(timezone.utc),
            "updated_at": datetime.now(timezone.utc),
            "estimated_completion": datetime.now(timezone.utc) + timedelta(minutes=30),
            "kot_generated": False
        },
        {
            "id": str(uuid.uuid4()),
            "customer_name": "Jane Smith", 
            "table_number": "T2",
            "items": [
                {
                    "menu_item_id": lassi["id"],
                    "menu_item_name": lassi["name"],
                    "quantity": 2,
                    "price": lassi["price"],
                    "special_instructions": "Extra sweet"
                }
            ],
            "total_amount": lassi["price"] * 2,
            "status": "served",
            "payment_status": "paid",
            "payment_method": "cash",
            "created_at": datetime.now(timezone.utc) - timedelta(hours=1),
            "updated_at": datetime.now(timezone.utc) - timedelta(minutes=30),
            "estimated_completion": datetime.now(timezone.utc) - timedelta(minutes=30),
            "kot_generated": True
        }
    ]
    
    await db.orders.insert_many(sample_orders)
    print(f"✅ Created {len(sample_orders)} sample orders")
    
    # Update table status
    await db.tables.update_one(
        {"table_number": "T1"},
        {"$set": {"status": "occupied", "current_order_id": sample_orders[0]["id"]}}
    )
    
    print("\n🎉 Database setup complete!")
    print("\n📊 Summary:")
    print(f"   • Menu Items: {len(menu_items)}")
    print(f"   • Tables: {len(tables)}")
    print(f"   • Sample Orders: {len(sample_orders)}")
    print(f"   • Database: {DB_NAME}")
    print(f"   • Connection: {MONGO_URL}")
    
    print("\n🔍 Next Steps:")
    print("1. Open MongoDB Compass")
    print("2. Connect to: mongodb://localhost:27017") 
    print("3. View database: taste_paradise")
    print("4. Start your Taste Paradise app!")
    
    client.close()

if __name__ == "__main__":
    try:
        asyncio.run(setup_database())
    except KeyboardInterrupt:
        print("\n\n👋 Setup cancelled by user")
    except Exception as e:
        print(f"\n❌ Error during setup: {e}")
        print("💡 Make sure MongoDB is running and accessible")