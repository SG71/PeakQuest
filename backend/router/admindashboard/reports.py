import os
from datetime import date, datetime, timezone
from flask import request, send_file
from sqlalchemy import func
from config import Config
from extension import db
from models import Trek, Booking
from models.enums import Booking_Status, Roles
from auth import role_required
from . import reports_bp

@reports_bp.get("/admin/reports")
@role_required(Roles.ADMIN.value)
def admin_reports():
    revenue_query = db.session.query(func.sum(Trek.price)).join(Booking, Trek.id == Booking.trek_id).filter(Booking.status == Booking_Status.COMPLETED).scalar()
    total_revenue = float(revenue_query) if revenue_query else 0.0
    status_counts = db.session.query(Booking.status, func.count(Booking.id)).group_by(Booking.status).all()
    booking_stats = {status.value: count for status, count in status_counts}

    current_month = datetime.now(timezone.utc).date().replace(day=1)
    months = []
    for offset in range(11, -1, -1):
        month_index = current_month.year * 12 + current_month.month - 1 - offset
        year, month_index = divmod(month_index, 12)
        month_start = date(year, month_index + 1, 1)
        months.append({
            "month": month_start.strftime("%Y-%m"),
            "label": month_start.strftime("%b %Y"),
            "bookings": 0,
            "participants": set(),
        })

    monthly_stats = {item["month"]: item for item in months}
    start_date = datetime.combine(
        date.fromisoformat(months[0]["month"] + "-01"), datetime.min.time()
    )
    bookings = db.session.query(
        Booking.booking_date, Booking.user_id, Booking.status
    ).filter(Booking.booking_date >= start_date).all()
    for booking_date, user_id, status in bookings:
        month = booking_date.strftime("%Y-%m")
        if month not in monthly_stats:
            continue
        monthly_stats[month]["bookings"] += 1
        if status != Booking_Status.CANCELLED:
            monthly_stats[month]["participants"].add(user_id)

    booking_trends = [
        {
            **item,
            "participants": len(item["participants"]),
        }
        for item in months
    ]
    popular_treks = (
        db.session.query(
            Trek.id,
            Trek.name,
            func.count(func.distinct(Booking.user_id)).label("participant_count"),
        )
        .join(Booking, Booking.trek_id == Trek.id)
        .filter(Booking.status != Booking_Status.CANCELLED)
        .group_by(Trek.id, Trek.name)
        .order_by(func.count(func.distinct(Booking.user_id)).desc(), Trek.name)
        .limit(5)
        .all()
    )

    return {
        "reports": {
            "total_revenue_from_completed": total_revenue,
            "bookings_by_status": booking_stats
        },
        "booking_trends": booking_trends,
        "popular_treks": [
            {
                "trek_id": trek_id,
                "name": name,
                "participants": participant_count,
            }
            for trek_id, name, participant_count in popular_treks
        ],
    }, 200

@reports_bp.post("/admin/reports/monthly")
@role_required(Roles.ADMIN.value)
def download_monthly_report():
    data = request.get_json()
    year = int(data.get("year"))
    month = int(data.get("month"))
    if not year or not month:
        return {"error": "Year or month value is required."}, 400
    if month < 1 or month > 12:
        return {"error": "Month must be between 1 and 12."}, 400
    report_path = os.path.join(
        Config.JOB_OUTPUT_DIR,
        f"trek_report_{year}_{month:02d}.pdf",
    )
    if not os.path.isfile(report_path):
        return {"error": "Monthly report not found."}, 404
    return send_file(
        report_path,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=os.path.basename(report_path),
    )
