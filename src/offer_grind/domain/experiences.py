from datetime import date


def validate_experience_date_range(
    start_date: date,
    end_date: date | None,
) -> None:
    if end_date is not None and end_date < start_date:
        raise ValueError("end_date must be greater than or equal to start_date.")
