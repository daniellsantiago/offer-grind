def get_missing_ready_fields(
    *,
    situation: str,
    task: str,
    action: str,
    result: str,
    has_metrics: bool,
    no_metrics: bool,
) -> list[str]:
    missing = [
        name
        for name, value in (
            ("situation", situation),
            ("task", task),
            ("action", action),
            ("result", result),
        )
        if not value.strip()
    ]
    if not has_metrics and not no_metrics:
        missing.append("metrics (or set no_metrics=true)")
    return missing


def validate_ready_story(
    *,
    situation: str,
    task: str,
    action: str,
    result: str,
    has_metrics: bool,
    no_metrics: bool,
) -> None:
    missing = get_missing_ready_fields(
        situation=situation,
        task=task,
        action=action,
        result=result,
        has_metrics=has_metrics,
        no_metrics=no_metrics,
    )
    if missing:
        raise ValueError(f"Story can't be ready: missing {', '.join(missing)}")
