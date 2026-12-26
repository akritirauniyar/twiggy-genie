
from app.models.user import User


users = {}


def create_user(user_id, name, email, phone):
    if user_id in users:
        return {
            "success": False,
            "message": "User already exists."
        }

    user = User(
        user_id=user_id,
        name=name,
        email=email,
        phone=phone
    )

    users[user_id] = user

    return {
        "success": True,
        "message": "User created successfully.",
        "user": user.to_dict()
    }


def get_user(user_id):
    user = users.get(user_id)

    if not user:
        return None

    return user.to_dict()


def update_user(user_id, name=None, email=None, phone=None):
    user = users.get(user_id)

    if not user:
        return {
            "success": False,
            "message": "User not found."
        }

    if name is not None:
        user.name = name

    if email is not None:
        user.email = email

    if phone is not None:
        user.phone = phone

    return {
        "success": True,
        "message": "User updated successfully.",
        "user": user.to_dict()
    }


def delete_user(user_id):
    if user_id not in users:
        return {
            "success": False,
            "message": "User not found."
        }

    del users[user_id]

    return {
        "success": True,
        "message": "User deleted successfully."
    }
