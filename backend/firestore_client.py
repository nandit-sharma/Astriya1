# backend/firestore_client.py
import os
import firebase_admin
from firebase_admin import credentials, firestore

# --- Initialization ---

# Get the path to the service account key from an environment variable
# This is the recommended way for security and portability.
SERVICE_ACCOUNT_KEY_PATH = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')

if not SERVICE_ACCOUNT_KEY_PATH:
    raise ValueError("The GOOGLE_APPLICATION_CREDENTIALS environment variable must be set.")

if not os.path.exists(SERVICE_ACCOUNT_KEY_PATH):
    raise FileNotFoundError(f"Service account key file not found at: {SERVICE_ACCOUNT_KEY_PATH}")

# Initialize the Firebase Admin SDK
cred = credentials.Certificate(SERVICE_ACCOUNT_KEY_PATH)

# Check if the app is already initialized to prevent errors during hot-reloading
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred)

db = firestore.client()

# --- Firestore Helper Functions ---

def store_user(uid, user_data):
    """Stores or updates a user's profile data in Firestore."""
    # The document ID will be the user's Firebase Auth UID
    user_ref = db.collection('users').document(uid)
    user_ref.set(user_data)
    return uid

def get_user(uid):
    """Retrieves a user's profile data from Firestore."""
    user_ref = db.collection('users').document(uid)
    user = user_ref.get()
    if user.exists:
        return user.to_dict()
    return None

def store_nakshatra_birthdays(uid, events):
    """Stores a list of computed nakshatra birthday events for a user."""
    # Each event is stored in a subcollection under the user's document
    # The document ID for each event is the year of the event
    for event in events:
        year = str(event['year'])
        event_ref = db.collection('users').document(uid).collection('nakshatra_birthdays').document(year)
        event_ref.set(event)

def get_user_events(uid):
    """Retrieves all nakshatra birthday events for a given user."""
    events_ref = db.collection('users').document(uid).collection('nakshatra_birthdays').order_by('year')
    events = events_ref.stream()
    return [event.to_dict() for event in events]

def get_all_users():
    """Retrieves all users from the Firestore database."""
    users_ref = db.collection('users')
    return users_ref.stream()
