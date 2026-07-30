from datetime import datetime, timezone

EXPERIMENTS = {
    "button_color": {
        "created_at": datetime(2026, 1, 1, tzinfo=timezone.utc),
        "options": {
            "#FF0000": 33.3,
            "#00FF00": 33.3,
            "#0000FF": 33.3,
        }
    },
    "price": {
        "created_at": datetime(2026, 1, 1, tzinfo=timezone.utc),
        "options": {
            "10": 75,
            "20": 10,
            "50": 5,
            "5": 10,
        }
    }
}
