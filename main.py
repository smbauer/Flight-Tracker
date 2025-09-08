from dotenv import load_dotenv
from data_manager import DataManager
from flight_data import FlightData
from flight_search import FlightSearch
from notification_manager import NotificationManager

load_dotenv()

def set_iata_codes(data_manager: DataManager, flight_search: FlightSearch) -> None:
    # call sheety api to see full list of flight deals
    sheet_data = data_manager.get_sheet_data()

    # check if any iataCode is missing and update it
    for row in sheet_data:
        if row["iataCode"] == "":
            iata_code = flight_search.get_iata_code(row["city"])
            print(f"Setting iataCode for {row['city']} to {iata_code}")
            update_data = {
                "price": {
                    "iataCode": iata_code
                    }
            }
            
            data_manager.update_row(row["id"], update_data)


if __name__ == "__main__":

    data_manager = DataManager()
    flight_search = FlightSearch()

    set_iata_codes(data_manager, flight_search)

    # Example usage: search for flights from Toronto (YYZ) to Mexico City (MEX) between specific dates
    flight_response = flight_search.search_flights(origin="YYZ", destination="MEX", start_date="2025-09-11")
    print(flight_response)