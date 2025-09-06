import os
import requests
from dotenv import load_dotenv

load_dotenv()

# params required to access sheety api
SHEETY_TOKEN = os.getenv("SHEETY_TOKEN")
SHEETY_USERNAME = os.getenv("SHEETY_USERNAME")
PROJECT_NAME = os.getenv("PROJECT_NAME")
SHEET_NAME = os.getenv("SHEET_NAME")
SHEETY_ENDPOINT = f"https://api.sheety.co/{SHEETY_USERNAME}/{PROJECT_NAME}/{SHEET_NAME}"

# This class is responsible for talking to the Google Sheet
class DataManager:
    def __init__(self):
        self.headers = {
            "Authorization": SHEETY_TOKEN
        }
        self.sheet_name = SHEET_NAME

    # Get all the data from the Google Sheet
    def get_sheet_data(self):
        response = requests.get(url=SHEETY_ENDPOINT, headers=self.headers)
        response.raise_for_status()
        return response.json().get(SHEET_NAME, [])
    
    # Update a specific row in the Google Sheet
    def update_row(self, row_id, data):
        update_data = {
            "price": data
        }
        response = requests.put(
            url=f"{SHEETY_ENDPOINT}/{row_id}",
            json=update_data,
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()