from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
import sqlite3
import uuid
import json
from datetime import datetime, timezone, timedelta
from enum import Enum
import os
import sys
from pathlib import Path

# Get the directory where the executable is located
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).parent

# Database file location
DB_PATH = BASE_DIR / "restaurant.db"

# Create the main app
app = FastAPI(title="Taste Paradise API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Enums
class OrderStatus(str, Enum):
    PENDING = "pending"
    COOKING = "cooking"
    READY = "ready"
    SERVED = "served"
    CANCELLED = "cancelled"

class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"

class PaymentMethod(str, Enum):
    CASH = "cash"
    ONLINE = "online"

class TableStatus(str, Enum):
    AVAILABLE = "available"
    OCCUPIED = "occupied"
    RESERVED = "reserved"
    CLEANING = "cleaning"

# Models
class MenuItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str = ""
    price: float
    category: str
    image_url: Optional[str] = None
    is_available: bool = True
    preparation_time: int = 15
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MenuItemCreate(BaseModel):
    name: str
    description: str = ""
    price: float
    category: str
    image_url: Optional[str] = None
    preparation_time: int = 15

class OrderItem(BaseModel):
    menu_item_id: str
    menu_item_name: str
    quantity: int
    price: float
    special_instructions: str = ""

class Order(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    customer_name: str = ""
    table_number: Optional[str] = None
    items: List[OrderItem]
    total_amount: float
    status: OrderStatus = OrderStatus.PENDING
    payment_status: PaymentStatus = PaymentStatus.PENDING
    payment_method: Optional[PaymentMethod] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    estimated_completion: Optional[datetime] = None
    kot_generated: bool = False

class OrderCreate(BaseModel):
    customer_name: str = ""
    table_number: Optional[str] = None
    items: List[OrderItem]

class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    payment_status: Optional[PaymentStatus] = None
    payment_method: Optional[PaymentMethod] = None

class RestaurantTable(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    table_number: str
    capacity: int = 4
    status: TableStatus = TableStatus.AVAILABLE
    current_order_id: Optional[str] = None
    position_x: int = 0
    position_y: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TableCreate(BaseModel):
    table_number: str
    capacity: int = 4
    position_x: int = 0
    position_y: int = 0

# Database initialization
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menu_items (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            image_url TEXT,
            is_available BOOLEAN DEFAULT 1,
            preparation_time INTEGER DEFAULT 15,
            created_at TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            customer_name TEXT,
            table_number TEXT,
            items TEXT,
            total_amount REAL,
            status TEXT DEFAULT 'pending',
            payment_status TEXT DEFAULT 'pending',
            payment_method TEXT,
            created_at TEXT,
            updated_at TEXT,
            estimated_completion TEXT,
            kot_generated BOOLEAN DEFAULT 0
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tables (
            id TEXT PRIMARY KEY,
            table_number TEXT UNIQUE,
            capacity INTEGER DEFAULT 4,
            status TEXT DEFAULT 'available',
            current_order_id TEXT,
            position_x INTEGER DEFAULT 0,
            position_y INTEGER DEFAULT 0,
            created_at TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

# Helper functions
def dict_factory(cursor, row):
    return dict(zip([col[0] for col in cursor.description], row))

# Initialize database on startup
init_db()

# API Endpoints
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now(timezone.utc)}

@app.get("/api/dashboard")
async def get_dashboard_stats():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    cursor.execute('SELECT COUNT(*) FROM orders WHERE created_at >= ?', (today.isoformat(),))
    today_orders = cursor.fetchone()[0]
    
    cursor.execute('SELECT COALESCE(SUM(total_amount), 0) FROM orders WHERE payment_status = "paid" AND created_at >= ?', (today.isoformat(),))
    today_revenue = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM orders WHERE status = "pending"')
    pending_orders = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM orders WHERE status = "cooking"')
    cooking_orders = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM orders WHERE status = "ready"')
    ready_orders = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM orders WHERE status = "served" AND created_at >= ?', (today.isoformat(),))
    served_orders = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM orders WHERE payment_status = "pending"')
    pending_payments = cursor.fetchone()[0]
    
    conn.close()
    
    kitchen_status = "active"
    if cooking_orders > 5:
        kitchen_status = "busy"
    elif cooking_orders == 0 and pending_orders == 0:
        kitchen_status = "offline"
    
    return {
        "today_orders": today_orders,
        "today_revenue": today_revenue,
        "pending_orders": pending_orders,
        "cooking_orders": cooking_orders,
        "ready_orders": ready_orders,
        "served_orders": served_orders,
        "kitchen_status": kitchen_status,
        "pending_payments": pending_payments
    }

@app.get("/api/menu")
async def get_menu():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM menu_items ORDER BY category, name')
    items = cursor.fetchall()
    conn.close()
    
    for item in items:
        if item['created_at']:
            item['created_at'] = datetime.fromisoformat(item['created_at'])
    
    return items

@app.post("/api/menu")
async def create_menu_item(item: MenuItemCreate):
    menu_item = MenuItem(**item.dict())
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO menu_items (id, name, description, price, category, image_url, is_available, preparation_time, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        menu_item.id, menu_item.name, menu_item.description, menu_item.price,
        menu_item.category, menu_item.image_url, menu_item.is_available,
        menu_item.preparation_time, menu_item.created_at.isoformat()
    ))
    
    conn.commit()
    conn.close()
    
    return menu_item

@app.delete("/api/menu/{item_id}")
async def delete_menu_item(item_id: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM menu_items WHERE id = ?', (item_id,))
    
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    conn.commit()
    conn.close()
    
    return {"message": "Menu item deleted successfully"}

@app.get("/api/orders")
async def get_orders():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM orders ORDER BY created_at DESC')
    orders = cursor.fetchall()
    conn.close()
    
    for order in orders:
        if order['items']:
            order['items'] = json.loads(order['items'])
        else:
            order['items'] = []
        
        for date_field in ['created_at', 'updated_at', 'estimated_completion']:
            if order[date_field]:
                order[date_field] = datetime.fromisoformat(order[date_field])
    
    return orders

@app.post("/api/orders")
async def create_order(order_data: OrderCreate):
    total_amount = sum(item.quantity * item.price for item in order_data.items)
    estimated_completion = datetime.now(timezone.utc) + timedelta(minutes=30)
    
    order = Order(
        **order_data.dict(),
        total_amount=total_amount,
        estimated_completion=estimated_completion
    )
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    items_json = json.dumps([item.dict() for item in order.items])
    
    cursor.execute('''
        INSERT INTO orders (id, customer_name, table_number, items, total_amount, status, 
                          payment_status, created_at, updated_at, estimated_completion, kot_generated)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        order.id, order.customer_name, order.table_number, items_json,
        order.total_amount, order.status, order.payment_status,
        order.created_at.isoformat(), order.updated_at.isoformat(),
        order.estimated_completion.isoformat(), order.kot_generated
    ))
    
    if order.table_number:
        cursor.execute('''
            UPDATE tables SET status = 'occupied', current_order_id = ? 
            WHERE table_number = ?
        ''', (order.id, order.table_number))
    
    conn.commit()
    conn.close()
    
    return order

@app.put("/api/orders/{order_id}")
async def update_order(order_id: str, update_data: OrderUpdate):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    update_fields = []
    update_values = []
    
    for field, value in update_data.dict().items():
        if value is not None:
            update_fields.append(f"{field} = ?")
            update_values.append(value)
    
    if update_fields:
        update_fields.append("updated_at = ?")
        update_values.append(datetime.now(timezone.utc).isoformat())
        update_values.append(order_id)
        
        query = f"UPDATE orders SET {', '.join(update_fields)} WHERE id = ?"
        cursor.execute(query, update_values)
    
    conn.commit()
    conn.close()
    
    return {"message": "Order updated successfully"}

@app.get("/api/tables")
async def get_tables():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM tables ORDER BY table_number')
    tables = cursor.fetchall()
    conn.close()
    
    for table in tables:
        if table['created_at']:
            table['created_at'] = datetime.fromisoformat(table['created_at'])
    
    return tables

@app.post("/api/tables")
async def create_table(table_data: TableCreate):
    table = RestaurantTable(**table_data.dict())
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO tables (id, table_number, capacity, status, current_order_id, 
                              position_x, position_y, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            table.id, table.table_number, table.capacity, table.status,
            table.current_order_id, table.position_x, table.position_y,
            table.created_at.isoformat()
        ))
        
        conn.commit()
        conn.close()
        return table
        
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=400, detail="Table number already exists")

@app.post("/api/tables/initialize-default")
async def initialize_default_tables():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM tables')
    existing_count = cursor.fetchone()[0]
    
    if existing_count > 0:
        conn.close()
        return {"message": f"Tables already exist ({existing_count} tables)"}
    
    default_tables = [
        {"table_number": "T1", "capacity": 4, "position_x": 0, "position_y": 0},
        {"table_number": "T2", "capacity": 4, "position_x": 1, "position_y": 0},
        {"table_number": "T3", "capacity": 6, "position_x": 2, "position_y": 0},
        {"table_number": "T4", "capacity": 4, "position_x": 3, "position_y": 0},
        {"table_number": "T5", "capacity": 2, "position_x": 0, "position_y": 1},
        {"table_number": "T6", "capacity": 2, "position_x": 1, "position_y": 1},
    ]
    
    for table_data in default_tables:
        table = RestaurantTable(**table_data)
        cursor.execute('''
            INSERT INTO tables (id, table_number, capacity, status, current_order_id,
                              position_x, position_y, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            table.id, table.table_number, table.capacity, table.status,
            table.current_order_id, table.position_x, table.position_y,
            table.created_at.isoformat()
        ))
    
    conn.commit()
    conn.close()
    
    return {"message": f"Created {len(default_tables)} default tables"}

@app.get("/api/kot")
async def get_kots():
    return []

@app.post("/api/kot/{order_id}")
async def generate_kot(order_id: str):
    return {"message": "KOT generated"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8002)