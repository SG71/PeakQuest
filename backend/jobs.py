import csv
import os
import smtplib
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from sqlalchemy import func
from celery_app import celery
from cache import invalidate_cache
from config import Config
from extension import db
from models import Booking, Trek, User
from models.enums import Booking_Status, Roles, Status, Trek_Status

def send_email(recipient, subject, body, attachment=None):
    message = EmailMessage()
    message["From"] = Config.MAIL_FROM
    message["To"] = recipient
    message["Subject"] = subject
    message.set_content(body)
    if attachment:
        content, filename, content_type = attachment
        message.add_attachment(
            content,
            maintype=content_type[0],
            subtype=content_type[1],
            filename=filename,
        )
    server = smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT, timeout=30)
    try:
        if Config.SMTP_USE_TLS:
            server.starttls()
        if Config.SMTP_USERNAME and Config.SMTP_PASSWORD:
            server.login(Config.SMTP_USERNAME, Config.SMTP_PASSWORD)
        server.send_message(message)
    finally:
        server.quit()

def previous_month():
    current_month = datetime.now(timezone.utc).date().replace(day=1)
    previous_month = current_month - timedelta(days=1)
    return previous_month.replace(day=1), current_month

def report_path(year, month):
    return os.path.join(Config.JOB_OUTPUT_DIR, f"trek_report_{year}_{month:02d}.pdf")

@celery.task(name="jobs.trek_reminders")
def upcoming_trek_reminders():
    reminder_date = datetime.now(timezone.utc).date() + timedelta(days=1)
    bookings = (
        db.session.query(Booking)
        .filter(
            Booking.status == Booking_Status.BOOKED,
            Booking.user.has(
                User.status == Status.ACTIVE
            ),
            Booking.trek.has(
                (Trek.start_date == reminder_date) &
                (Trek.status != Trek_Status.COMPLETED)
            ),
        )
        .all()
    )
    treks_for_each_user = defaultdict(list)
    users = {}
    for booking in bookings:
        user = booking.user
        trek = booking.trek
        users[user.id] = user
        treks_for_each_user[user.id].append(trek)
    for user_id, treks in treks_for_each_user.items():
        trek_list = ""
        for trek in treks:
            trek_list += (
                f"{trek.name} at {trek.location} starts at time {trek.start_date.isoformat()}\n"
            )
        send_email(
            users[user_id].email,
            "Reminder: your trek starts tomorrow",
            f"Hello {users[user_id].name},\n\n"
            f"This is a reminder for your upcoming trek:\n"
            f"{trek_list}\n",
        )
    return len(treks_for_each_user)

@celery.task(name="jobs.close_expired_treks")
def close_expired_treks():
    today = datetime.now(timezone.utc).date()
    expired_treks = Trek.query.filter(
        Trek.end_date < today,
        Trek.status.notin_([Trek_Status.CLOSED, Trek_Status.COMPLETED]),
    ).all()
    if not expired_treks:
        return 0
    for trek in expired_treks:
        trek.status = Trek_Status.CLOSED
    db.session.commit()
    invalidate_cache()
    return len(expired_treks)

@celery.task(name="jobs.monthly_report")
def generate_monthly_report():
    start_date, end_date = previous_month()
    completed_treks = (
        Trek.query.filter(
            Trek.status == Trek_Status.COMPLETED,
            Trek.end_date >= start_date,
            Trek.end_date < end_date,
        )
        .count()
    )
    participants = (
        Booking.query.filter(
            Booking.status == Booking_Status.COMPLETED,
            Booking.completed_at >= start_date,
            Booking.completed_at < end_date,
        )
        .count()
    )
    popular_treks = (
        db.session.query(Trek.name, func.count(Booking.id).label("participants"))
        .join(Booking, Booking.trek_id == Trek.id)
        .filter(
            Booking.status == Booking_Status.COMPLETED,
            Booking.completed_at >= start_date,
            Booking.completed_at < end_date,
        )
        .group_by(Trek.id, Trek.name)
        .order_by(func.count(Booking.id).desc(), Trek.name)
        .limit(5)
        .all()
    )
    os.makedirs(Config.JOB_OUTPUT_DIR, exist_ok=True)
    output_path = report_path(start_date.year, start_date.month)
    pdf = canvas.Canvas(output_path, pagesize=letter)
    width, height = letter
    y = height - 50
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, y, f"Trekking Activity Report - {start_date.strftime('%B %Y')}")
    y -= 40
    pdf.drawString(50, y, f"Treks conducted: {completed_treks}")
    y -= 25
    pdf.drawString(50, y, f"Participants: {participants}")
    y -= 40
    pdf.drawString(50, y, "Popular Treks")
    y -= 25
    for name, count in popular_treks:
        pdf.drawString(50, y, f"{name} - {count} participants")
        y -= 20
    pdf.save()
    admins = User.query.filter_by(role=Roles.ADMIN, status=Status.ACTIVE).all()
    filename = os.path.basename(output_path)
    with open(output_path, "rb") as file:
        report_content = file.read()
    attachment = (
        report_content,
        filename,
        ("application", "pdf"),
    )
    subject = f"Trekking activity report - {start_date:%B %Y}"
    body = "The monthly trekking activity report is attached."
    for admin in admins:
        send_email(
            admin.email,
            subject,
            body,
            attachment,
        )
    return output_path

@celery.task(name="jobs.export_trekking_history")
def export_trekking_history(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        raise ValueError("The user requesting this export no longer exists.")
    os.makedirs(Config.EXPORT_DIR, exist_ok=True)
    task_id = export_trekking_history.request.id
    export_path = os.path.join(Config.EXPORT_DIR, f"{task_id}.csv")
    bookings = (
        Booking.query
        .filter_by(user_id=user.id)
        .order_by(Booking.booking_date.desc())
        .all()
    )
    headers = [
        "booking_id",
        "trek_id",
        "trek_name",
        "location",
        "start_date",
        "end_date",
        "booking_date",
        "booking_status",
        "completed_at",
        "cancelled_at",
    ]
    with open(export_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)
        for booking in bookings:
            trek = booking.trek
            writer.writerow([
                booking.id,
                trek.id,
                trek.name,
                trek.location,
                trek.start_date.isoformat(),
                trek.end_date.isoformat(),
                booking.booking_date.isoformat(),
                booking.status.value,
                booking.completed_at.isoformat() if booking.completed_at else "",
                booking.cancelled_at.isoformat() if booking.cancelled_at else "",
            ])
    with open(export_path, "rb") as file:
        export_content = file.read()
    attachment = (
        export_content,
        os.path.basename(export_path),
        ("text", "csv"),
    )
    send_email(
        user.email,
        "Your trekking history export is ready",
        "Your trekking history CSV export is attached.",
        attachment,
    )
    return task_id