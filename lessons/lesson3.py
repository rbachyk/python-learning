import json
import os

import httpx
from dotenv import load_dotenv


load_dotenv()


def fetch_users():
    url = "https://jsonplaceholder.typicode.com/users"
    response = httpx.get(url)
    response.raise_for_status()
    return response.json()


def is_from_city(user, city):
    return user.get("address", {}).get("city") == city


def has_email_domain(user, domain):
    return user.get("email", "").endswith(domain)


def matches_filters(user, city, domain):
    return is_from_city(user, city) and has_email_domain(user, domain)


def extract_user_summary(user):
    return {
        "name": user.get("name"),
        "email": user.get("email"),
        "city": user.get("address", {}).get("city"),
    }


def save_json(filepath, data):
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def load_json(filepath):
    with open(filepath, "r", encoding="utf-8") as file:
        return json.load(file)


def main():
    target_city = os.getenv("TARGET_CITY")
    target_email_domain = os.getenv("TARGET_EMAIL_DOMAIN")
    output_file = os.getenv("OUTPUT_FILE", "output.json")

    users = fetch_users()

    filtered_users = [
        extract_user_summary(user)
        for user in users
        if matches_filters(user, target_city, target_email_domain)
    ]

    save_json(output_file, filtered_users)

    loaded_users = load_json(output_file)

    print("Saved and loaded users:")
    for user in loaded_users:
        print(user)


if __name__ == "__main__":
    main()