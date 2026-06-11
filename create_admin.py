from backend.models.models import create_user

if __name__ == "__main__":
    username = "admin"
    password = "admin123"
    role = "admin"
    create_user(username, password, role)
    print(f"Admin user '{username}' created with password '{password}' and role '{role}'.")
