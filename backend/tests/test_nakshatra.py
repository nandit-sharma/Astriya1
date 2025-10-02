# backend/tests/test_nakshatra.py
import pytest
from datetime import datetime
from pytz import utc
from backend.swisseph_utils import get_moon_sidereal_longitude, get_nakshatra, find_nakshatra_transit

# --- Test Cases ---
# These test cases use known astrological data for validation.
# The expected values can be verified with astrological software like Jagannatha Hora.

# Test Case 1: A known date and time
TEST_DATE_1_UTC = datetime(2023, 10, 26, 1, 30, 0, tzinfo=utc)
EXPECTED_LON_1 = 34.86  # Approximate sidereal longitude
EXPECTED_NAK_INDEX_1 = 2       # Krittika
EXPECTED_NAK_NAME_1 = "Krittika"

# Test Case 2: Another known date, different nakshatra
TEST_DATE_2_UTC = datetime(1990, 1, 1, 12, 0, 0, tzinfo=utc)
EXPECTED_LON_2 = 250.22 # Approximate sidereal longitude
EXPECTED_NAK_INDEX_2 = 19      # Purva Ashadha
EXPECTED_NAK_NAME_2 = "Purva Ashadha"

# --- Unit Tests ---

def test_get_moon_sidereal_longitude():
    """Tests the calculation of the Moon's sidereal longitude."""
    # Test with the first known date
    lon1 = get_moon_sidereal_longitude(TEST_DATE_1_UTC)
    assert lon1 == pytest.approx(EXPECTED_LON_1, abs=0.1) # Use approximation due to potential minor variations
    
    # Test with the second known date
    lon2 = get_moon_sidereal_longitude(TEST_DATE_2_UTC)
    assert lon2 == pytest.approx(EXPECTED_LON_2, abs=0.1)

def test_get_nakshatra():
    """Tests the mapping of a longitude to the correct Nakshatra."""
    # Test with the longitude from the first case
    index1, name1 = get_nakshatra(EXPECTED_LON_1)
    assert index1 == EXPECTED_NAK_INDEX_1
    assert name1 == EXPECTED_NAK_NAME_1

    # Test with the longitude from the second case
    index2, name2 = get_nakshatra(EXPECTED_LON_2)
    assert index2 == EXPECTED_NAK_INDEX_2
    assert name2 == EXPECTED_NAK_NAME_2
    
    # Test a boundary case (start of Ashwini)
    index3, name3 = get_nakshatra(0.1)
    assert index3 == 0
    assert name3 == "Ashwini"

    # Test another boundary case (end of Revati)
    index4, name4 = get_nakshatra(359.9)
    assert index4 == 26
    assert name4 == "Revati"

def test_find_nakshatra_transit():
    """
    Tests the function that finds the exact moment of a Nakshatra transit.
    This test finds the start of Krittika (Nakshatra #2) in October 2023.
    The expected result can be verified with external astrological software.
    """
    # We are looking for the moment the Moon enters Krittika (index 2)
    target_nakshatra_index = 2 
    # The boundary of Krittika is 2 * (360/27) = 26.666... degrees
    
    # We start our search from a few days before the expected transit
    start_search_dt = datetime(2023, 10, 24, 0, 0, 0, tzinfo=utc)
    
    # Find the transit
    transit_time = find_nakshatra_transit(target_nakshatra_index, start_search_dt)
    
    # The known transit time is around Oct 25, 2023, 13:40 UTC.
    expected_transit_time = datetime(2023, 10, 25, 13, 40, tzinfo=utc)
    
    # We check if our result is very close to the expected time (e.g., within a few minutes)
    time_difference = abs((transit_time - expected_transit_time).total_seconds())
    assert time_difference < 120 # Assert the result is within 2 minutes of the known value

    # Also, let's verify the longitude at the exact moment of transit
    transit_lon = get_moon_sidereal_longitude(transit_time)
    nakshatra_boundary = target_nakshatra_index * (360.0 / 27.0)
    # The longitude at the moment of transit should be extremely close to the boundary
    assert transit_lon == pytest.approx(nakshatra_boundary, abs=1e-4)
