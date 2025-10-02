# backend/swisseph_utils.py
import swisseph as swe
import datetime
from pytz import timezone, utc
from scipy.optimize import brentq

# --- Constants ---
# Set the ayanamsha to Lahiri
swe.set_sid_mode(swe.SIDM_LAHIRI)

# Define the Nakshatras
NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishtha",
    "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]
NAKSHATRA_SPAN = 360 / 27  # Each nakshatra spans 13 degrees 20 minutes

# --- Core Calculation Functions ---

def get_moon_sidereal_longitude(dt_utc):
    """Calculates the sidereal longitude of the Moon for a given UTC datetime."""
    jd_utc = swe.utc_to_jd(dt_utc.year, dt_utc.month, dt_utc.day, dt_utc.hour, dt_utc.minute, dt_utc.second, 1)[1]
    # The swe.fixstar_ut function with a star name of ",m" returns planetary body positions
    # The flag 2048 stands for SEFLG_SIDEREAL
    moon_data = swe.fixstar_ut(",m", jd_utc, 2048)
    return moon_data[0] # Sidereal longitude

def get_nakshatra(sidereal_longitude):
    """Determines the Nakshatra and its index from a given sidereal longitude."""
    # Normalize longitude to the range 0-360
    lon = sidereal_longitude % 360
    # Calculate the index of the nakshatra
    nakshatra_index = int(lon / NAKSHATRA_SPAN)
    nakshatra_name = NAKSHATRAS[nakshatra_index]
    return nakshatra_index, nakshatra_name

def _target_longitude_difference(jd_utc, target_lon):
    """
    Helper function for the root-finding algorithm.
    Calculates the difference between the Moon's current longitude and the target longitude.
    The difference is adjusted to be within -180 to 180 to handle the 360/0 degree wrap-around.
    """
    current_lon = get_moon_sidereal_longitude(swe.jdut_to_utc(jd_utc, 1))
    diff = (current_lon - target_lon + 180) % 360 - 180
    return diff

def find_nakshatra_transit(target_nakshatra_index, start_dt_utc):
    """
    Finds the exact UTC datetime when the Moon enters a specific Nakshatra.

    Args:
        target_nakshatra_index: The index (0-26) of the target Nakshatra.
        start_dt_utc: The UTC datetime from which to start the search.

    Returns:
        A datetime object in UTC representing the moment of transit.
    """
    target_lon = target_nakshatra_index * NAKSHATRA_SPAN

    # --- Step 1: Coarse search to find a day where the transit occurs ---
    # Search in one-day intervals to find a window where the longitude crosses the target.
    # The Moon moves about 13.2 degrees per day, so this is a safe interval.
    start_jd = swe.utc_to_jd(start_dt_utc.year, start_dt_utc.month, start_dt_utc.day, 0, 0, 0, 1)[1]
    jd1 = start_jd
    jd2 = start_jd + 1
    
    # We look for a sign change in the longitude difference
    # We test up to 30 days, which is more than one lunar cycle
    for _ in range(30):
        diff1 = _target_longitude_difference(jd1, target_lon)
        diff2 = _target_longitude_difference(jd2, target_lon)
        
        # If the signs are different, the transit happened between jd1 and jd2
        if diff1 * diff2 < 0:
            break
        jd1 += 1
        jd2 += 1
    else:
        raise RuntimeError("Could not find a transit window within 30 days.")

    # --- Step 2: Fine-grained search using a root-finding algorithm ---
    # Use the Brentq method to find the precise moment of transit (the root of the difference function).
    try:
        transit_jd = brentq(_target_longitude_difference, jd1, jd2, args=(target_lon,), xtol=1e-9)
    except ValueError:
        # This can happen if the signs are not different, which we check for, but as a fallback
        raise RuntimeError("Root finding failed. The transit may not be within the bracket.")
    
    # Convert the Julian Day of transit back to a UTC datetime object
    transit_utc_tuple = swe.jdut_to_utc(transit_jd, 1) # Gregorian calendar
    transit_datetime = datetime.datetime(*transit_utc_tuple, tzinfo=utc)
    
    return transit_datetime

# --- Main Public Function ---

def compute_nakshatra_birthdays(birth_iso_local, birth_timezone, lat, lon, num_years=5):
    """
    Computes the next N nakshatra birthdays for a given user.

    Args:
        birth_iso_local (str): Birth datetime in ISO format (e.g., "1990-01-15T10:30:00").
        birth_timezone (str): The IANA timezone name (e.g., "America/New_York").
        lat (float): Latitude of birth.
        lon (float): Longitude of birth.
        num_years (int): Number of future birthdays to calculate.

    Returns:
        list: A list of dictionaries, each containing details of a nakshatra birthday.
    """
    # Set observer location for topocentric calculations if needed, though not strictly necessary for this logic
    swe.set_topo(lon, lat, 0)
    
    # Parse birth time and convert to UTC
    local_tz = timezone(birth_timezone)
    birth_dt_local = datetime.datetime.fromisoformat(birth_iso_local)
    birth_dt_local = local_tz.localize(birth_dt_local) # Make it timezone-aware
    birth_dt_utc = birth_dt_local.astimezone(utc)

    # Get the nakshatra at birth
    birth_lon = get_moon_sidereal_longitude(birth_dt_utc)
    birth_nakshatra_index, birth_nakshatra_name = get_nakshatra(birth_lon)

    # --- Calculate future birthdays ---
    events = []
    current_year = datetime.datetime.now(utc).year

    for i in range(num_years):
        search_start_year = current_year + i
        
        # Start searching from the beginning of the user's birth month in the target year
        search_start_dt = datetime.datetime(search_start_year, birth_dt_utc.month, 1, tzinfo=utc)

        # Find the transit time
        transit_utc = find_nakshatra_transit(birth_nakshatra_index, search_start_dt)
        transit_local = transit_utc.astimezone(local_tz)
        
        events.append({
            "year": transit_local.year,
            "nakshatra_index": birth_nakshatra_index,
            "nakshatra_name": birth_nakshatra_name,
            "utc_time": transit_utc.isoformat(),
            "local_time": transit_local.isoformat(),
        })

    return events
