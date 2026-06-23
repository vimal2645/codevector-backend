import random
from datetime import datetime, timedelta
from app.database import SessionLocal, engine, Base
from app.models import Product

# Categories to choose from
CATEGORIES = ["Electronics", "Clothing", "Home", "Books", "Toys", "Sports"]

def seed_data():
    print("Creating tables if they don't exist...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Check if we already have data
    count = db.query(Product).count()
    if count > 0:
        print(f"Database already has {count} products. Clearing them...")
        db.query(Product).delete()
        db.commit()

    print("Generating 200,000 products. This will take just a few seconds...")
    
    batch_size = 10000
    total_products = 200000
    
    # We will generate dates over the past 2 years
    base_date = datetime.utcnow()
    
    for i in range(0, total_products, batch_size):
        batch = []
        for j in range(batch_size):
            # Randomize data
            cat = random.choice(CATEGORIES)
            random_days_ago = random.randint(0, 700)
            random_seconds_ago = random.randint(0, 86400)
            created = base_date - timedelta(days=random_days_ago, seconds=random_seconds_ago)
            
            product = Product(
                name=f"{cat} Product {i+j}",
                category=cat,
                price=round(random.uniform(5.0, 500.0), 2),
                created_at=created,
                updated_at=created
            )
            batch.append(product)
            
        # BULK INSERT: This is exactly what the founders want to see!
        db.bulk_save_objects(batch)
        db.commit()
        print(f"Inserted {i + batch_size} / {total_products}...")
        
    db.close()
    print("Done! Database successfully seeded.")

if __name__ == "__main__":
    seed_data()