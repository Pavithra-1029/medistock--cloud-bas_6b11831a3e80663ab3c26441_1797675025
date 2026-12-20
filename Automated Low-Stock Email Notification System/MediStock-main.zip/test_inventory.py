
from inventory import update_stock

try:
    result = update_stock("MED002", -10)
    print("Updated stock:")
    print(result)

except Exception as error:
    print("Stock update prevented:")
    print(error)
