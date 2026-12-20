
from database import get_inventory_table

try:
    table = get_inventory_table()

    # Check table connection
    table.load()

    print("DynamoDB connection successful!")
    print("Table name:", table.table_name)
    print("Table key schema:", table.key_schema)

except Exception as e:
    print("DynamoDB connection failed!")
    print("Error:", e)
