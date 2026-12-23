import os
import requests
from dotenv import load_dotenv

load_dotenv()

IEEE_API_KEY = os.getenv("IEEE_API_KEY")

if not IEEE_API_KEY:
    print("ERROR: IEEE_API_KEY was not found in the .env file.")
    raise SystemExit(1)

url = "https://ieeexploreapi.ieee.org/api/v1/search/articles"

params = {
    "apikey": IEEE_API_KEY,
    "format": "json",
    "querytext": "machine learning",
    "start_record": 1,
    "max_records": 2,
}

try:
    response = requests.get(
        url,
        params=params,
        timeout=30,
    )

    print("HTTP Status:", response.status_code)

    if response.status_code == 200:
        data = response.json()

        print("IEEE API connection successful.")
        print("Response keys:", list(data.keys()))

        articles = data.get("articles", [])

        if isinstance(articles, dict):
            articles = articles.get("article", [])

        print("Number of articles returned:", len(articles))

        for index, article in enumerate(articles, start=1):
            print(f"\nPaper {index}:")
            print(
                "Title:",
                article.get("title") or article.get("article_title")
            )
            print("DOI:", article.get("doi"))

    elif response.status_code == 401:
        print("ERROR: Unauthorized. Check your IEEE API key.")

    elif response.status_code == 403:
        print("ERROR: Forbidden. Check API access permissions.")

    elif response.status_code == 429:
        print("ERROR: Rate limit exceeded. Try again later.")

    else:
        print("API request failed.")
        print("Response:", response.text[:1000])

except requests.exceptions.RequestException as error:
    print("Network error:", error)