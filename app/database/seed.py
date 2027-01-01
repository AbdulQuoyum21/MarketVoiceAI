
from app.database.connection  import engine

from app.database.connection import Base, SessionLocal
from app.models import Product, InventoryLog

Base.metadata.create_all(bind=engine)
products = [
       {
        "name": "rice 50kg",
        "aliases": '["bag of rice", "50kg rice", "rice"]',
        "unit": "bag",
        "stock_qty": 25,
        "unit_price": 85000,
        "stock_price": 2125000,
        "low_stock_threshold": 5
    },
    {
        "name": "beans",
        "aliases": '["brown beans", "white beans"]',
        "unit": "bag",
        "stock_qty": 18,
        "unit_price": 65000,
        "stock_price": 1170000,
        "low_stock_threshold": 4
    },
    {
        "name": "garri",
        "aliases": '["yellow garri", "white garri"]',
        "unit": "paint",
        "stock_qty": 40,
        "unit_price": 3500,
        "stock_price": 140000,
        "low_stock_threshold": 8
    },
    {
        "name": "vegetable oil",
        "aliases": '["cooking oil", "groundnut oil"]',
        "unit": "litre",
        "stock_qty": 30,
        "unit_price": 2500,
        "stock_price": 75000,
        "low_stock_threshold": 5
    },
    {
        "name": "palm oil",
        "aliases": '["red oil"]',
        "unit": "litre",
        "stock_qty": 20,
        "unit_price": 2200,
        "stock_price": 44000,
        "low_stock_threshold": 5
    },
    {
        "name": "sugar",
        "aliases": '["granulated sugar"]',
        "unit": "kg",
        "stock_qty": 35,
        "unit_price": 1800,
        "stock_price": 63000,
        "low_stock_threshold": 5
    },
    {
        "name": "salt",
        "aliases": '["table salt"]',
        "unit": "sachet",
        "stock_qty": 100,
        "unit_price": 200,
        "stock_price": 20000,
        "low_stock_threshold": 20
    },
    {
        "name": "indomie noodles",
        "aliases": '["indomie", "noodles"]',
        "unit": "carton",
        "stock_qty": 15,
        "unit_price": 16000,
        "stock_price": 240000,
        "low_stock_threshold": 3
    },
    {
        "name": "milo",
        "aliases": '["milo sachet", "milo drink"]',
        "unit": "sachet",
        "stock_qty": 80,
        "unit_price": 250,
        "stock_price": 20000,
        "low_stock_threshold": 15
    },
    {
        "name": "peak milk",
        "aliases": '["peak", "peak evaporated milk"]',
        "unit": "tin",
        "stock_qty": 50,
        "unit_price": 1200,
        "stock_price": 60000,
        "low_stock_threshold": 10
    },
    {
        "name": "coca cola",
        "aliases": '["coke", "coca-cola"]',
        "unit": "crate",
        "stock_qty": 12,
        "unit_price": 8500,
        "stock_price": 102000,
        "low_stock_threshold": 3
    },
    {
        "name": "bottled water",
        "aliases": '["water", "table water"]',
        "unit": "pack",
        "stock_qty": 25,
        "unit_price": 2500,
        "stock_price": 62500,
        "low_stock_threshold": 5
    },
    {
        "name": "eggs",
        "aliases": '["egg", "crate of eggs"]',
        "unit": "crate",
        "stock_qty": 10,
        "unit_price": 6500,
        "stock_price": 65000,
        "low_stock_threshold": 3
    },
    {
        "name": "bread",
        "aliases": '["sliced bread", "loaf of bread"]',
        "unit": "loaf",
        "stock_qty": 20,
        "unit_price": 1800,
        "stock_price": 36000,
        "low_stock_threshold": 5
    },
    {
        "name": "spaghetti",
        "aliases": '["pasta", "spag"]',
        "unit": "carton",
        "stock_qty": 18,
        "unit_price": 14000,
        "stock_price": 252000,
        "low_stock_threshold": 4
    }

]


def seed_products():
    db = SessionLocal()

    try:
        for product_data in products:
            existing_product = (
                db.query(Product)
                .filter(Product.name == product_data["name"])
                .first()
            )

            if existing_product is None:
                db.add(Product(**product_data))

        db.commit()
        print("Product seed completed successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_products()
