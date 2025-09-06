import json
import requests
import os
import datetime as dt
from dotenv import load_dotenv

from data_manager import DataManager
from flight_data import FlightData
from flight_search import FlightSearch
from notification_manager import NotificationManager

load_dotenv()

data_manager = DataManager()

# params required to access amadeus api
AMADEUS_API_KEY = os.getenv("AMADEUS_API_KEY")
AMADEUS_API_SECRET = os.getenv("AMADEUS_API_SECRET")
AMADEUS_ENDPOINT = "https://test.api.amadeus.com/v1"
AMADEUS_AUTH_URL = f"{AMADEUS_ENDPOINT}/security/oauth2/token"
AMADEUS_DESTINATION_URL = f"{AMADEUS_ENDPOINT}/shopping/flight-destinations"
AMADEUS_CITIES_URL = f"{AMADEUS_ENDPOINT}/reference-data/locations/cities"

TOKEN_FILE = "amadeus_token.json"

def load_token():
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r") as f:
            data = json.load(f)
            expiry = dt.datetime.fromisoformat(data["expiry"])
            if dt.datetime.now() < expiry:
                return data["token"], expiry
    return None, None

def save_token(token, expiry):
    with open(TOKEN_FILE, "w") as f:
        json.dump({"token": token, "expiry": expiry.isoformat()}, f)

def get_amadeus_access_token():
    token, expiry = load_token()
    if token and expiry and dt.datetime.now() < expiry:
        print(f"Using cached token. Expires at {expiry}")
        return token
    response = requests.post(
        url=AMADEUS_AUTH_URL,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={
            "grant_type": "client_credentials",
            "client_id": AMADEUS_API_KEY,
            "client_secret": AMADEUS_API_SECRET
        }
    )
    response_data = response.json()
    token_expiry = dt.datetime.now() + dt.timedelta(seconds=response_data.get("expires_in"))
    print(f'Token granted. Token will expire at {token_expiry}.')
    save_token(response_data.get("access_token"), token_expiry)
    return response_data.get("access_token")

def get_iata_code(city):
    access_token = get_amadeus_access_token()
    headers = {
        "Authorization": f"Bearer {access_token}"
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


def set_iata_codes():
    # call sheety api to see full list of flight deals
    sheet_data = data_manager.get_sheet_data()

    # check if any iataCode is missing and update it
    for row in sheet_data:
        if row["iataCode"] == "":
            iata_code = get_iata_code(row["city"])
            print(f"Setting iataCode for {row['city']} to {iata_code}")
            update_data = {
                    "iataCode": iata_code
            }
            
            data_manager.update_row(row["id"], update_data)


if __name__ == "__main__":
    set_iata_codes()