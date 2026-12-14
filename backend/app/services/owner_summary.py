from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.models.table_session import TableSession

# Restaurant days run on Indian time (UTC+05:30). A fixed offset avoids needing a
# timezone database, which Windows doesn't include.
IST = timezone(timedelta(hours=5, minutes=30))


def daily_summary(db: Session, restaurant_id: int, day: date) -> dict:
    """Totals of completed payments for one restaurant day, split by online and cash."""
    start = datetime.combine(day, time.min, tzinfo=IST)
    end = start + timedelta(days=1)

    rows = (
        db.query(
            Payment.method,
            func.coalesce(func.sum(Payment.amount_paise), 0),
            func.count(Payment.id),
        )
        .join(TableSession, Payment.session_id == TableSession.id)
        .filter(
            TableSession.restaurant_id == restaurant_id,
            Payment.status == "completed",
            Payment.created_at >= start,
            Payment.created_at < end,
        )
        .group_by(Payment.method)
        .all()
    )
    by_method = {method: (int(total), int(count)) for method, total, count in rows}
    online_paise, online_count = by_method.get("online", (0, 0))
    cash_paise, cash_count = by_method.get("cash", (0, 0))

    return {
        "day": day.isoformat(),
        "total_paise": online_paise + cash_paise,
        "online_paise": online_paise,
        "cash_paise": cash_paise,
        # Each completed payment closes one bill, so the two counts add up to the bills paid.
        "bills_paid": online_count + cash_count,
    }