"""
Supply Chain API
================
FastAPI service that:
1. Generates supply chain dummy data on startup
2. Provides query endpoints for agents to access the data
"""

from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from faker import Faker
import uuid
import hashlib
import random
import os
from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel

# Database connection
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://admin:changeme123@postgres:5432/supply_chain")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

app = FastAPI(title="Supply Chain API", version="1.0.0")

# Pydantic models for API responses
class Personnel(BaseModel):
    person_id: str
    full_name: str
    rank: str
    ship_name: str
    role: str

class Recipe(BaseModel):
    recipe_id: int
    recipe_name: str
    ingredient_name: str
    amount: float
    unit: str

class Inventory(BaseModel):
    ingredient_id: int
    ingredient_name: str
    quantity: float
    unit: str

class QueryResponse(BaseModel):
    sql_query: str
    results: List[dict]
    row_count: int

# ============================================================================
# STARTUP: Generate Supply Chain Data
# ============================================================================

@app.on_event("startup")
async def generate_supply_chain_data():
    """Generate all supply chain data on startup"""
    
    print("🚀 Initializing Supply Chain Database...")
    
    session = SessionLocal()
    
    try:
        # Check if data already exists
        result = session.execute(text("SELECT COUNT(*) FROM personnel")).scalar()
        if result > 0:
            print("✅ Data already exists, skipping generation")
            return
        
        print("📦 Generating personnel...")
        generate_personnel(session)
        
        print("📦 Generating recipes...")
        generate_recipes(session)
        
        print("📦 Generating inventory...")
        generate_inventory(session)
        
        session.commit()
        print("✅ Supply Chain Database initialized successfully!")
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error initializing database: {e}")
        raise
    finally:
        session.close()

def generate_personnel(session):
    """Generate 300 fake crew members"""
    fake = Faker()
    Faker.seed(42)
    random.seed(42)
    
    ranks = ["E1", "E3", "E4", "E5", "E6", "O1", "O2", "O3"]
    roles = ["line", "staff"]
    batch_id = str(uuid.uuid4())
    
    personnel_data = []
    for _ in range(300):
        ssn = fake.ssn()
        ssn_hash = hashlib.sha256(ssn.encode()).hexdigest()
        
        personnel_data.append({
            "person_id": str(uuid.uuid4()),
            "full_name": fake.name(),
            "ssn_hash": ssn_hash,
            "rank": random.choice(ranks),
            "ship_name": "USS Alexandria",
            "role": random.choices(roles, weights=[0.75, 0.25])[0],
            "batch_id": batch_id,
            "load_time_utc": datetime.utcnow()
        })
    
    # Bulk insert
    session.execute(
        text("""
            INSERT INTO personnel 
            (person_id, full_name, ssn_hash, rank, ship_name, role, batch_id, load_time_utc)
            VALUES (:person_id, :full_name, :ssn_hash, :rank, :ship_name, :role, :batch_id, :load_time_utc)
        """),
        personnel_data
    )

def generate_recipes(session):
    """Generate realistic recipes with proper portions"""
    recipes_data = [
        # Chickpea Tomato Stew
        (1, "Chickpea Tomato Stew", 1, "Heat olive oil.", 1, "Chickpeas (Canned)", 0.125, "can"),
        (1, "Chickpea Tomato Stew", 2, "Add tomatoes.", 2, "Crushed Tomatoes (Canned)", 0.125, "can"),
        (1, "Chickpea Tomato Stew", 3, "Simmer.", 3, "Olive Oil", 0.5, "tbsp"),
        (1, "Chickpea Tomato Stew", 4, "Season.", 4, "Garlic Powder", 0.125, "tsp"),
        (1, "Chickpea Tomato Stew", 4, "Season.", 5, "Salt", 0.25, "tsp"),
        (1, "Chickpea Tomato Stew", 4, "Season.", 6, "Black Pepper", 0.125, "tsp"),
        
        # Tuna Pasta
        (2, "Tuna Pasta", 1, "Cook pasta.", 7, "Pasta (Dry)", 2, "oz"),
        (2, "Tuna Pasta", 2, "Drain.", 8, "Tuna (Canned)", 0.75, "oz"),
        (2, "Tuna Pasta", 3, "Mix.", 4, "Garlic Powder", 0.125, "tsp"),
        (2, "Tuna Pasta", 3, "Mix.", 5, "Salt", 0.25, "tsp"),
        (2, "Tuna Pasta", 3, "Mix.", 6, "Black Pepper", 0.125, "tsp"),
        
        # Lentil Curry
        (3, "Lentil Curry", 1, "Boil lentils.", 9, "Lentils (Dry)", 0.25, "cup"),
        (3, "Lentil Curry", 2, "Add coconut milk.", 10, "Coconut Milk (Canned)", 0.15, "can"),
        (3, "Lentil Curry", 3, "Season.", 11, "Curry Powder", 0.5, "tsp"),
        (3, "Lentil Curry", 3, "Season.", 5, "Salt", 0.25, "tsp"),
        (3, "Lentil Curry", 3, "Season.", 6, "Black Pepper", 0.125, "tsp"),
        
        # Peanut Noodle Bowl
        (4, "Peanut Noodle Bowl", 1, "Cook noodles.", 7, "Pasta (Dry)", 2, "oz"),
        (4, "Peanut Noodle Bowl", 2, "Mix sauce.", 12, "Peanut Butter", 1, "tbsp"),
        (4, "Peanut Noodle Bowl", 2, "Mix sauce.", 13, "Soy Sauce", 0.5, "tbsp"),
        (4, "Peanut Noodle Bowl", 2, "Mix sauce.", 4, "Garlic Powder", 0.125, "tsp"),
        
        # Rice & Bean Skillet
        (5, "Rice & Bean Skillet", 1, "Cook rice.", 14, "White Rice (Dry)", 0.25, "cup"),
        (5, "Rice & Bean Skillet", 2, "Heat beans.", 15, "Black Beans (Canned)", 0.125, "can"),
        (5, "Rice & Bean Skillet", 2, "Heat beans.", 3, "Olive Oil", 0.5, "tbsp"),
        (5, "Rice & Bean Skillet", 2, "Heat beans.", 16, "Chili Powder", 0.25, "tsp"),
        (5, "Rice & Bean Skillet", 2, "Heat beans.", 5, "Salt", 0.25, "tsp"),
    ]
    
    for recipe in recipes_data:
        session.execute(
            text("""
                INSERT INTO recipes 
                (recipe_id, recipe_name, step_number, step_text, ingredient_id, ingredient_name, amount, unit)
                VALUES (:recipe_id, :recipe_name, :step_number, :step_text, :ingredient_id, :ingredient_name, :amount, :unit)
            """),
            {
                "recipe_id": recipe[0],
                "recipe_name": recipe[1],
                "step_number": recipe[2],
                "step_text": recipe[3],
                "ingredient_id": recipe[4],
                "ingredient_name": recipe[5],
                "amount": recipe[6],
                "unit": recipe[7]
            }
        )

def generate_inventory(session):
    """Generate 50-day inventory with 20% buffer"""
    inventory_data = [
        (1, "Chickpeas (Canned)", 450, "cans"),
        (8, "Tuna (Canned)", 540, "cans"),
        (9, "Lentils (Dry)", 450, "lbs"),
        (15, "Black Beans (Canned)", 450, "cans"),
        (7, "Pasta (Dry)", 900, "lbs"),
        (14, "White Rice (Dry)", 450, "lbs"),
        (2, "Crushed Tomatoes (Canned)", 450, "cans"),
        (3, "Olive Oil", 14.1, "gallons"),
        (12, "Peanut Butter", 112.5, "lbs"),
        (10, "Coconut Milk (Canned)", 540, "cans"),
        (13, "Soy Sauce", 7.0, "gallons"),
        (4, "Garlic Powder", 14.1, "lbs"),
        (5, "Salt", 37.5, "lbs"),
        (6, "Black Pepper", 14.1, "lbs"),
        (11, "Curry Powder", 18.8, "lbs"),
        (16, "Chili Powder", 9.4, "lbs"),
    ]
    
    for item in inventory_data:
        session.execute(
            text("""
                INSERT INTO inventory 
                (inventory_id, ship_name, location_id, ingredient_id, ingredient_name, quantity, unit, load_date)
                VALUES (:inventory_id, :ship_name, :location_id, :ingredient_id, :ingredient_name, :quantity, :unit, :load_date)
            """),
            {
                "inventory_id": str(uuid.uuid4()),
                "ship_name": "USS Alexandria",
                "location_id": 1,
                "ingredient_id": item[0],
                "ingredient_name": item[1],
                "quantity": item[2],
                "unit": item[3],
                "load_date": date.today()
            }
        )

# ============================================================================
# API ENDPOINTS (for Agent to Query)
# ============================================================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Supply Chain API",
        "version": "1.0.0"
    }

@app.get("/personnel", response_model=List[Personnel])
async def get_personnel(limit: int = Query(default=10, le=300)):
    """Get personnel roster"""
    session = SessionLocal()
    try:
        result = session.execute(
            text("SELECT person_id, full_name, rank, ship_name, role FROM personnel LIMIT :limit"),
            {"limit": limit}
        )
        return [
            {
                "person_id": str(row[0]),
                "full_name": row[1],
                "rank": row[2],
                "ship_name": row[3],
                "role": row[4]
            }
            for row in result
        ]
    finally:
        session.close()

@app.get("/recipes", response_model=List[Recipe])
async def get_recipes(recipe_name: Optional[str] = None):
    """Get recipes (optionally filter by name)"""
    session = SessionLocal()
    try:
        if recipe_name:
            result = session.execute(
                text("""
                    SELECT DISTINCT recipe_id, recipe_name, ingredient_name, amount, unit 
                    FROM recipes 
                    WHERE recipe_name = :recipe_name
                    ORDER BY ingredient_name
                """),
                {"recipe_name": recipe_name}
            )
        else:
            result = session.execute(
                text("""
                    SELECT DISTINCT recipe_id, recipe_name, ingredient_name, amount, unit 
                    FROM recipes 
                    ORDER BY recipe_name, ingredient_name
                """)
            )
        
        return [
            {
                "recipe_id": row[0],
                "recipe_name": row[1],
                "ingredient_name": row[2],
                "amount": float(row[3]),
                "unit": row[4]
            }
            for row in result
        ]
    finally:
        session.close()

@app.get("/inventory", response_model=List[Inventory])
async def get_inventory():
    """Get current inventory"""
    session = SessionLocal()
    try:
        result = session.execute(
            text("""
                SELECT ingredient_id, ingredient_name, quantity, unit 
                FROM inventory 
                ORDER BY ingredient_name
            """)
        )
        return [
            {
                "ingredient_id": row[0],
                "ingredient_name": row[1],
                "quantity": float(row[2]),
                "unit": row[3]
            }
            for row in result
        ]
    finally:
        session.close()

@app.post("/query", response_model=QueryResponse)
async def execute_query(sql: str):
    """
    Execute a custom SQL query (for agent use)
    WARNING: This is a demo endpoint - in production, use parameterized queries!
    """
    session = SessionLocal()
    try:
        # Basic SQL injection prevention (whitelist approach)
        dangerous_keywords = ["DROP", "DELETE", "INSERT", "UPDATE", "ALTER", "CREATE", "TRUNCATE"]
        sql_upper = sql.upper()
        
        for keyword in dangerous_keywords:
            if keyword in sql_upper:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Dangerous SQL keyword '{keyword}' not allowed"
                )
        
        result = session.execute(text(sql))
        
        # Convert results to list of dicts
        rows = []
        for row in result:
            rows.append(dict(row._mapping))
        
        return {
            "sql_query": sql,
            "results": rows,
            "row_count": len(rows)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        session.close()

@app.get("/stats")
async def get_stats():
    """Get database statistics"""
    session = SessionLocal()
    try:
        personnel_count = session.execute(text("SELECT COUNT(*) FROM personnel")).scalar()
        recipe_count = session.execute(text("SELECT COUNT(DISTINCT recipe_id) FROM recipes")).scalar()
        inventory_count = session.execute(text("SELECT COUNT(*) FROM inventory")).scalar()
        
        return {
            "personnel_count": personnel_count,
            "recipe_count": recipe_count,
            "inventory_items": inventory_count,
            "ship_name": "USS Alexandria",
            "supply_days": 50
        }
    finally:
        session.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
