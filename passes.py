# Find when a satellite passes over Denver.

from zoneinfo import ZoneInfo

from skyfield.api import EarthSatellite, load, wgs84

from orbit import get_tle   # reuse the function you already wrote

# where we're standing: Denver's latitude, longitude, and height above sea level
DENVER = wgs84.latlon(39.74, -104.99, elevation_m=1609)
DENVER_TIME = ZoneInfo("America/Denver")

# ignore passes lower than 10 degrees, trees and buildings block those
MIN_ALTITUDE = 10

EVENT_NAMES = ("rises", "highest", "sets")


def next_passes(catnr, hours=24):
    # split the saved data into its 3 lines: name, line 1, line 2
    name, line1, line2 = get_tle(catnr).strip().splitlines()

    ts = load.timescale()                      # Skyfield's clock
    sat = EarthSatellite(line1, line2, name.strip(), ts)

    start = ts.now()
    end = start + hours / 24                   # Skyfield counts in days

    # find every time the satellite rises, peaks, and sets over Denver
    times, events = sat.find_events(DENVER, start, end, altitude_degrees=MIN_ALTITUDE)

    results = []                               # collect lines instead of printing them
    for t, event in zip(times, events):
        # where it is in the sky at that moment, seen from Denver
        altitude, azimuth, distance = (sat - DENVER).at(t).altaz()
        local = t.astimezone(DENVER_TIME).strftime("%a %b %d %I:%M %p")
        results.append(f"{local}  {EVENT_NAMES[event]:8} "
                       f"height {altitude.degrees:3.0f}°  direction {azimuth.degrees:3.0f}°")
    return results


if __name__ == "__main__":
    for line in next_passes(25544):
        print(line)