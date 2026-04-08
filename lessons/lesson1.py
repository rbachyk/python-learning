import httpx

def fetch_users():
    url = "https://jsonplaceholder.typicode.com/users"
    response = httpx.get(url)
    return response.json()

def filter_users(users):
    result = []

    for user in users:
        if (user["address"]["city"]) == "South Elvis":
            result.append(user)

    return result

def main():
    users = fetch_users()
    filtered = filter_users(users)

    print("Filtered users:")
    for user in filtered:
        print(user["name"] + " " + user["email"])

if __name__ == "__main__":
    main()