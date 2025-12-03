import requests
import firebase_admin
from firebase_admin import credentials, db
from datetime import datetime, timezone
import time

firebaseServiceAccountKeyPath = "PRIVATE"
firebaseAdminApp = firebase_admin.initialize_app(
    credentials.Certificate(firebaseServiceAccountKeyPath),
    {'databaseURL': 'PRIVATE'}
)

API_KEY = "PRIVATE"
CONTRACT_NAME = "dublin"
API_URL = f"https://api.jcdecaux.com/vls/v1/stations?contract={CONTRACT_NAME}&apiKey={API_KEY}"

while True:
    try:
        response = requests.get(API_URL)
        response.raise_for_status()
        stations = response.json()

        stationUpdates = {}

        for station in stations:
            stationUpdates[station['number']] = {
                "name": station['name'],
                "address": station.get('address', ''),
                "latitude": station['position']['lat'],
                "longitude": station['position']['lng'],
                "availableBikes": station['available_bikes'],
                "availableBikeStands": station['available_bike_stands'],
                "status": station['status'],
                "lastUpdate": datetime.fromtimestamp(station['last_update']/1000, tz=timezone.utc).isoformat()
            }
            
        db.reference('dublinBikesRealtime').update(stationUpdates)
        print(f"[{datetime.now(timezone.utc).isoformat()}] Updated {len(stationUpdates)} stations.")

    except Exception as e:
        print(f"Error fetching/updating stations: {e}")

    time.sleep(60)
