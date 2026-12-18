import os

from pydantic import Field
from dotenv import load_dotenv
from serpapi import GoogleSearch

from tools.images import get_image


load_dotenv()


def get_formatted_hotels_info(hotels: list) -> str:
    formatted_hotels = []

    for hotel in hotels:
        formatted_hotels.append(hotel.get("name", "Unknown Hotel"))

        # Price
        if "rate_per_night" in hotel:
            rate = hotel["rate_per_night"].get("lowest", "N/A")
        elif "price" in hotel:
            rate = hotel["price"]
        elif "extracted_price" in hotel:
            rate = hotel["extracted_price"]
        else:
            rate = "Not Available"

        formatted_hotels.append(f"Rate per night: {rate}")

        # Rating
        if "overall_rating" in hotel:
            reviews = hotel.get("reviews", "No reviews")
            formatted_hotels.append(
                f"Rating: {hotel['overall_rating']} ({reviews})"
            )

        # Location rating
        if "location_rating" in hotel:
            formatted_hotels.append(
                f"Location Rating: {hotel['location_rating']}"
            )

        # Amenities
        amenities = hotel.get("amenities", [])
        if amenities:
            formatted_hotels.append(
                f"Amenities: {', '.join(amenities[:7])}"
            )

        # Image
        images = hotel.get("images", [])
        if images:
            hotel_name = hotel.get("name")
            image = get_image(hotel_name)

            if image:
                formatted_hotels.append(f"![{hotel_name}]({image})")

        formatted_hotels.append("")

    return "\n".join(formatted_hotels)


def find_hotels(
    city: str = Field(..., description="The city where the hotels are located"),
    check_in_date: str = Field(
        ..., description="The check-in date in the format YYYY-MM-DD"
    ),
    check_out_date: str = Field(
        None, description="The check-out date in the format YYYY-MM-DD"
    ),
) -> str:
    """
    Find hotels in a specific city.
    """

    SERPAPI_KEY = os.getenv("SERPAPI_KEY")
    params = {
        "engine": "google_hotels",
        "q": city,
        "hl": "en",
        "gl": "us",
        "check_in_date": check_in_date,
        "check_out_date": check_out_date,
        "currency": "INR",
        "api_key": SERPAPI_KEY,
    }

    try:
        print(f"\n> Finding hotels in {city}\n")
        search = GoogleSearch(params)
        results = search.get_dict()
        if "error" in results:
            raise ValueError(f"SerpAPI error: {results['error']}")
        hotels_data = results.get("properties", [])
        first_line = f"Accommodations in {city}:"
        return first_line + "\n\n" + get_formatted_hotels_info(hotels_data[:5])
    except Exception as e:
        raise Exception(f"Failed to find hotels: {str(e)}")
