
from database import get_inventory_table
from botocore.exceptions import ClientError

# Connect to DynamoDB inventory table
table = get_inventory_table()


# ==========================================
# STEP 3.2 - MEDICINE RECORD OPERATIONS
# ==========================================

# 1. Add a new medicine
def add_medicine(medicine_id, medicine_name, quantity,
                 batch_number, expiry_date, min_stock):

    try:
        table.put_item(
            Item={
                "medicine_id": medicine_id,
                "medicine_name": medicine_name,
                "quantity": int(quantity),
                "batch_number": batch_number,
                "expiry_date": expiry_date,
                "min_stock": int(min_stock)
            },
            ConditionExpression="attribute_not_exists(medicine_id)"
        )

        return "Medicine added successfully!"

    except ClientError as error:
        if error.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return "Medicine ID already exists."
        raise


# 2. View all medicines
def view_medicines():
    response = table.scan()
    return response.get("Items", [])


# 3. View one medicine by ID
def get_medicine(medicine_id):
    response = table.get_item(
        Key={"medicine_id": medicine_id}
    )
    return response.get("Item")


# 4. Update medicine details
def update_medicine(medicine_id, quantity=None,
                    batch_number=None, expiry_date=None,
                    min_stock=None):

    updates = {
        "quantity": quantity,
        "batch_number": batch_number,
        "expiry_date": expiry_date,
        "min_stock": min_stock
    }

    expression_parts = []
    names = {}
    values = {}

    for field, value in updates.items():
        if value is not None:
            expression_parts.append(f"#{field} = :{field}")
            names[f"#{field}"] = field
            values[f":{field}"] = (
                int(value) if field in ("quantity", "min_stock")
                else value
            )

    if not expression_parts:
        return "No changes provided."

    response = table.update_item(
        Key={"medicine_id": medicine_id},
        UpdateExpression="SET " + ", ".join(expression_parts),
        ExpressionAttributeNames=names,
        ExpressionAttributeValues=values,
        ConditionExpression="attribute_exists(medicine_id)",
        ReturnValues="ALL_NEW"
    )

    return response.get("Attributes", {})


# 5. Delete a medicine
def delete_medicine(medicine_id):
    table.delete_item(
        Key={"medicine_id": medicine_id},
        ConditionExpression="attribute_exists(medicine_id)"
    )

    return "Medicine deleted successfully!"


# ==========================================
# STEP 3.3 - STOCK MANAGEMENT FUNCTIONS
# ==========================================

# 6. Increase or decrease stock quantity
def update_stock(medicine_id, quantity_change):

    quantity_change = int(quantity_change)

    if quantity_change == 0:
        return "No stock change provided."

    minimum_quantity = abs(quantity_change) if quantity_change < 0 else 0

    response = table.update_item(
        Key={"medicine_id": medicine_id},
        UpdateExpression="SET quantity = quantity + :change",
        ExpressionAttributeValues={
            ":change": quantity_change,
            ":minimum": minimum_quantity
        },
        ConditionExpression=(
            "attribute_exists(medicine_id) AND quantity >= :minimum"
        ),
        ReturnValues="ALL_NEW"
    )

    return response.get("Attributes", {})


# 7. Check medicines with low stock
def check_low_stock():

    medicines = view_medicines()
    low_stock = []

    for medicine in medicines:
        if int(medicine["quantity"]) <= int(medicine["min_stock"]):
            low_stock.append(medicine)

    return low_stock


# 8. Check stock availability
def check_stock_availability(medicine_id):

    medicine = get_medicine(medicine_id)

    if medicine is None:
        return "Medicine not found."

    if int(medicine["quantity"]) > 0:
        return "Medicine is available."

    return "Medicine is out of stock."
