
import json

from app.database.connection import SessionLocal
from app.models import Product


def check_stock(item_name: str):
    """
    Find a product using its name or spoken aliases
    and return its current inventory information.
    """

    db = SessionLocal()

    try:
        search_name = item_name.strip().lower()

        products = db.query(Product).all()

        matches = []

        for product in products:

            # Check the main product name
            if search_name == product.name.lower():
                matches.append(product)
                continue

            # Convert stored aliases from JSON text into a Python list
            aliases = json.loads(product.aliases or "[]")

            # Check whether the spoken name matches an alias
            if search_name in [alias.lower() for alias in aliases]:
                matches.append(product)

        # Product was not found
        if not matches:
            return {
                "status": "not_found",
                "message": f"Product '{item_name}' was not found."
            }

        # Multiple products matched
        if len(matches) > 1:
            return {
                "status": "ambiguous",
                "suggestions": [
                    product.name for product in matches
                ]
            }

        product = matches[0]

        return {
            "status": "success",
            "product": product.name,
            "available_quantity": product.stock_qty,
            "unit": product.unit,
            "unit_price": product.unit_price,
            "low_stock": (
                product.stock_qty <= product.low_stock_threshold
            )
        }

    finally:
        db.close()
