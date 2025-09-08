import json
import os
import requests
import datetime as dt
from dotenv import load_dotenv

load_dotenv()

AMADEUS_API_KEY = os.getenv("AMADEUS_API_KEY")
AMADEUS_API_SECRET = os.getenv("AMADEUS_API_SECRET")
AMADEUS_ENDPOINT = "https://test.api.amadeus.com"
AMADEUS_AUTH_URL = f"{AMADEUS_ENDPOINT}/v1/security/oauth2/token"
AMADEUS_DESTINATION_URL = f"{AMADEUS_ENDPOINT}/v1/shopping/flight-destinations"
AMADEUS_CITIES_URL = f"{AMADEUS_ENDPOINT}/v1/reference-data/locations/cities"
AMADEUS_FLIGHTS_URL = f"{AMADEUS_ENDPOINT}/v2/shopping/flight-offers"

TOKEN_FILE = "amadeus_token.json"

class FlightSearch:
    #This class is responsible for talking to the Flight Search API.
    def __init__(self) -> None:
        self._api_key = AMADEUS_API_KEY
        self._api_secret = AMADEUS_API_SECRET
        self._token = self.get_access_token()

    def load_token(self):
        if os.path.exists(TOKEN_FILE):
            with open(TOKEN_FILE, "r") as f:
                data = json.load(f)
                expiry = dt.datetime.fromisoformat(data["expiry"])
                if dt.datetime.now() < expiry:
                    return data["token"], expiry
        return None, None
    
    def save_token(self, token, expiry):
        with open(TOKEN_FILE, "w") as f:
            json.dump({"token": token, "expiry": expiry.isoformat()}, f)
            
    def get_access_token(self):
        token, expiry = self.load_token()
        if token and expiry and dt.datetime.now() < expiry:
            print(f"Using cached token. Expires at {expiry}")
            return token
        response = requests.post(
            url=AMADEUS_AUTH_URL,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            data={
                "grant_type": "client_credentials",
                "client_id": self._api_key,
                "client_secret": self._api_secret
            }
        )
        response.raise_for_status()
        return response.json().get("access_token")

    def get_iata_code(self, city):
        headers = {
            "Authorization": f"Bearer {self._token}"
        }
        params = {
            "keyword": city,
            "max": 1
        }
        response = requests.get(url=AMADEUS_CITIES_URL, headers=headers, params=params)
        response_data = response.json()
        if "data" in response_data and len(response_data["data"]) > 0:
            return response_data["data"][0]["iataCode"]
        else:
            print(f"No IATA code found for city: {city}")
            return None

    def search_flights(self, origin="YYZ", destination="MEX", start_date="2025-09-11"):
        headers = {
            "Authorization": f"Bearer {self._token}"
        }
        params = {
            "originLocationCode": origin,
            "destinationLocationCode": destination,
            "departureDate": start_date,
            "adults": 1,
            "nonStop": "true",
            "currencyCode": "CAD",
            "max": 3
        }
        response = requests.get(url=AMADEUS_FLIGHTS_URL, headers=headers, params=params)
        response.raise_for_status()
        return response.json().get("data", [])