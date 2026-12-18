import os
from serpapi import GoogleSearch
from dotenv import load_dotenv

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")


def get_image(query: str):
    params = {
        "engine": "google_images",
        "q": query,
        "ijn": "0",
        "api_key": SERPAPI_KEY,
    }

    search = GoogleSearch(params)
    results = search.get_dict()

    images = results.get("images_results", [])

    if not images:
        return None

    image = images[0]

    print(image)

    # Try different possible keys returned by SerpAPI
    for key in (
        "original",
        "image",
        "thumbnail",
        "thumbnail_url",
        "link",
    ):
        if key in image:
            return image[key]

    return None