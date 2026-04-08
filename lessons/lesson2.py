import httpx

def fetch_users():
    url = "https://jsonplaceholder.typicode.com/users"
    response = httpx.get(url)
    return response.json()

def is_from_city(user, city):
    return user.get("address", {}).get("city") == city

def filter_users_by_city(users, city):
    return [u for u in users if is_from_city(u, city)]

def has_biz_email(user):
    return user.get("email", "").endswith(".biz")

def filter_users_by_biz_email(users):
    return [u for u in users if has_biz_email(u)]

def extract_user_summary(user):
    return {
        "name": user.get("name"),
        "email": user.get("email"),
        "city": user.get("address", {}).get("city")
    }

def main():
    users = fetch_users()
    filtered = filter_users_by_biz_email(filter_users_by_city(users, "South Elvis"))

    for user in users:
        print(extract_user_summary(user))



if __name__ == "__main__":
    main()