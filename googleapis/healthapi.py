"""Google Health API wrapper for hydration tracking."""

from datetime import date, datetime, timedelta, timezone

from . import googleapi

health_service = googleapi.Service('health', v='v4')

HYDRATION = 'users/me/dataTypes/hydration-log'


def add_water(ml: float) -> None:
    """Log water consumption at the current time.

    Args:
        ml: Amount of water consumed, in milliliters.

    Raises:
        ValueError: If the amount is not positive.
    """
    if ml <= 0:
        raise ValueError("Amount of water must be positive.")

    now = datetime.now(timezone.utc)

    health_service().users().dataTypes().dataPoints().create(
        parent=HYDRATION,
        body={
            'hydrationLog': {
                'interval': {
                    'startTime': (now - timedelta(seconds=1)).isoformat(),
                    'endTime': now.isoformat(),
                },
                'amountConsumed': {
                    'milliliters': ml,
                },
            },
        },
    ).execute()


def get_water(day: date | None = None) -> float:
    """Get the total water consumption for a given day.

    Args:
        day: Calendar date to query. Defaults to today.

    Returns:
        Total water consumption in milliliters across all sources,
        or zero if no water was logged that day.
    """
    if day is None:
        day = date.today()

    def civil_date(d: date) -> dict[str, int]:
        """Convert a date to Google's calendar date format."""
        return {'year': d.year, 'month': d.month, 'day': d.day}

    response = health_service().users().dataTypes().dataPoints().dailyRollUp(
        parent=HYDRATION,
        body={
            'range': {
                'start': {'date': civil_date(day)},
                'end': {'date': civil_date(day + timedelta(days=1))},
            },
        },
    ).execute()

    points = response.get('rollupDataPoints', [])
    if not points:
        return 0.0

    return float(points[0]['hydrationLog']['amountConsumed']['millilitersSum'])


if __name__ == '__main__':
    print(get_water())
