# backend/scheduler.py
from backend.firestore_client import get_all_users, store_nakshatra_birthdays
from backend.swisseph_utils import compute_nakshatra_birthdays
import datetime

def run_scheduler():
    """
    This function is intended to be called by a scheduled job (e.g., Google Cloud Scheduler)
    once a year. It iterates through all registered users and computes their nakshatra
    birthday for the upcoming year.
    """
    print("Scheduler run initiated.")
    all_users = get_all_users()
    current_year = datetime.datetime.now().year
    users_processed = 0

    for user in all_users:
        user_data = user.to_dict()
        uid = user.id
        print(f"Processing user: {uid}")
        
        try:
            # Compute the nakshatra birthday for the *next* year
            events = compute_nakshatra_birthdays(
                birth_iso_local=user_data['birth_iso_local'],
                birth_timezone=user_data['birth_timezone'],
                lat=user_data['lat'],
                lon=user_data['lon'],
                num_years=1 # We only need to compute for the upcoming year
            )
            
            if events:
                # Store the computed event in Firestore
                store_nakshatra_birthdays(uid, events)
                print(f"  - Successfully computed and stored event for {events[0]['year']}.")
                
                # TODO: Trigger FCM Notification
                # In a real application, you would add logic here to check if the event
                # is approaching and send a notification via Firebase Cloud Messaging.
                # Example: send_fcm_notification(uid, events[0])

            users_processed += 1
        except Exception as e:
            # Log the error and continue with the next user
            print(f"  - FAILED to process user {uid}: {str(e)}")

    result_summary = f"Processed {users_processed} users."
    print(f"Scheduler run finished. {result_summary}")
    return {"summary": result_summary, "users_processed": users_processed}

# Placeholder for a function that would send an FCM notification
# def send_fcm_notification(uid, event_details):
#     # Logic to get user's FCM token from Firestore
#     # and send a message using the firebase-admin SDK.
#     pass
