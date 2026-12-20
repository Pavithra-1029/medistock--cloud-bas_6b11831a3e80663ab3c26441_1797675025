import uuid
from boto3.dynamodb.conditions import Attr
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_users_table


def find_user_by_email(email):
    table = get_users_table()
    response = table.scan(
        FilterExpression=Attr("email").eq(email.strip().lower())
    )
    items = response.get("Items", [])
    return items[0] if items else None


def register_user(name, email, password, role="Staff"):
    email = email.strip().lower()
    if find_user_by_email(email):
        return False, "An account with this email already exists."

    user_id = str(uuid.uuid4())
    password_hash = generate_password_hash(password)

    table = get_users_table()
    table.put_item(
        Item={
            "user_id": user_id,
            "name": name.strip(),
            "email": email,
            "password_hash": password_hash,
            "role": role,
        }
    )
    return True, "Account created successfully."


def authenticate_user(email, password):
    user = find_user_by_email(email)
    if not user:
        return None

    if check_password_hash(user["password_hash"], password):
        return {
            "user_id": user["user_id"],
            "name": user.get("name", ""),
            "email": user["email"],
            "role": user.get("role", "Staff"),
        }
    return None