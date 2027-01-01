import json

from app.database.connection import SessionLocal
from app.models import Product, InventoryLog


def find_product(db, item_name: str) -> dict:
    """Find a product in the database using its name or spoken aliases.

    Args:
        db: An active SQLAlchemy database session.
        item_name: The product name or spoken alias to search for.
    """

    search_name = item_name.strip().lower()

    products = db.query(Product).all()

    matches = []

    for product in products:

        # Check the main product name
        if search_name == product.name.lower():
            matches.append(product)
            continue

        # Convert stored aliases into a Python list
        aliases = json.loads(product.aliases or "[]")

        # Check whether the name matches an alias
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
            "suggestions": [product.name for product in matches]
        }

    return {
        "status": "success",
        "product": matches[0]
    }


def check_stock(item_name: str) -> dict:
    """Find a product and return its current inventory information, price, and stock status.

    Args:
        item_name: The name or spoken alias of the product to check.
    """

    db = SessionLocal()

    try:
        result = find_product(db, item_name)

        if result["status"] != "success":
            return result

        product = result["product"]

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


def get_low_stock_items() -> list[dict]:
    """Return all products whose stock has reached or fallen below their low-stock threshold.

    Returns:
        A list of dictionaries containing each low-stock product's name, quantity, unit, and threshold.
    """

    db = SessionLocal()

    try:
        products = db.query(Product).filter(
            Product.stock_qty <= Product.low_stock_threshold
        ).all()

        return [
            {
                "product": product.name,
                "available_quantity": product.stock_qty,
                "unit": product.unit,
                "low_stock_threshold": product.low_stock_threshold
            }
            for product in products
        ]

    finally:
        db.close()


def update_stock(item_name: str, quantity: float, action: str) -> dict:
    """Add or remove stock for a product and record the transaction in the inventory log.

    Args:
        item_name: The name or spoken alias of the product to update.
        quantity: Positive number of units to add or remove.
        action: Must be either 'add' or 'remove'.
    """

    db = SessionLocal()

    try:
        action = action.strip().lower()

        # Validate the quantity
        if quantity <= 0:
            return {
                "status": "error",
                "message": "Quantity must be greater than zero."
            }

        # Validate the action
        if action not in ("add", "remove"):
            return {
                "status": "error",
                "message": "Action must be 'add' or 'remove'."
            }

        # Find the product using its name or aliases
        result = find_product(db, item_name)

        if result["status"] != "success":
            return result

        product = result["product"]

        # Determine the stock change
        if action == "add":
            change_qty = quantity

        else:
            change_qty = -quantity

            # Prevent stock from becoming negative
            if product.stock_qty < quantity:
                return {
                    "status": "insufficient_stock",
                    "message": (
                        f"Only {product.stock_qty} "
                        f"{product.unit} available."
                    )
                }

        # Update product stock
        product.stock_qty += change_qty
        product.stock_price += change_qty * product.unit_price
        # Record the stock movement
        log = InventoryLog(
            product_id=product.id,
            change_qty=change_qty,
            reason=action,
            note=f"Stock {action} operation"
        )

        db.add(log)
        db.commit()

        return {
            "status": "success",
            "product": product.name,
            "new_stock": product.stock_qty,
            "unit": product.unit,
            "action": action
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
