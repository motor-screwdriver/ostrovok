"""Print the same gateway photo URLs that hotel cards receive (run inside api)."""

import json
from urllib.request import urlopen


def main() -> None:
    offset = 0
    while True:
        with urlopen(f"http://localhost:8000/api/v1/hotels?limit=100&offset={offset}", timeout=20) as response:
            hotels = json.load(response)
        for hotel in hotels:
            url = hotel.get("photo_url")
            if url and url.startswith("/media/"):
                print(url)
                if "/330px-" in url:
                    print(url.replace("/330px-", "/960px-"))
        if len(hotels) < 100:
            return
        offset += 100


if __name__ == "__main__":
    main()
