import unittest
from datetime import date, datetime, timedelta, timezone
from unittest.mock import patch

from marshmallow import ValidationError
from flask_jwt_extended import create_access_token

from app import create_app
from config import Config
from extension import db
from models import Booking, Trek, User
from models.enums import (
    Booking_Status,
    Difficulties,
    Roles,
    Trek_Status,
)
from schemas import (
    StaffCreateSchema,
    StaffUpdateSchema,
    UserProfileUpdateSchema,
    UserRegistrationSchema,
)

class AccountValidationTests(unittest.TestCase):
    def test_user_registration_rejects_invalid_email(self):
        with self.assertRaises(ValidationError) as error:
            UserRegistrationSchema().load(
                {
                    "name": "Trekker",
                    "username": "TREKKER",
                    "email": "not-an-email",
                    "phone": "1234567890",
                    "password": "Correct Horse Battery Staple 29!",
                }
            )
        self.assertIn("email", error.exception.messages)

    def test_weak_password_is_rejected_for_user_and_staff(self):
        user_payload = {
            "name": "Trekker",
            "username": "trekker",
            "email": "trekker@example.com",
            "phone": "1234567890",
            "password": "password123",
        }
        staff_payload = {
            **user_payload,
            "email": "staff@example.com",
            "exp": 2,
        }
        with self.assertRaises(ValidationError):
            UserRegistrationSchema().load(user_payload)
        with self.assertRaises(ValidationError):
            StaffCreateSchema().load(staff_payload)

    def test_registration_normalizes_email_and_username(self):
        result = UserRegistrationSchema().load(
            {
                "name": "Trekker",
                "username": " TREKKER ",
                "email": " TREKKER@EXAMPLE.COM ",
                "phone": "1234567890",
                "password": "Correct Horse Battery Staple 29!",
            }
        )
        self.assertEqual(result["username"], "trekker")
        self.assertEqual(result["email"], "trekker@example.com")
        self.assertEqual(result["name"], "Trekker")

    def test_phone_is_required_and_must_contain_ten_digits(self):
        payload = {
            "name": "Trekker",
            "username": "trekker",
            "email": "trekker@example.com",
            "password": "Correct Horse Battery Staple 29!",
        }
        with self.assertRaises(ValidationError) as missing_phone:
            UserRegistrationSchema().load(payload)
        self.assertIn("phone", missing_phone.exception.messages)

        with self.assertRaises(ValidationError) as invalid_phone:
            UserRegistrationSchema().load({**payload, "phone": "12345"})
        self.assertIn("phone", invalid_phone.exception.messages)

        with self.assertRaises(ValidationError) as profile_without_phone:
            UserProfileUpdateSchema().load({"name": "Trekker"})
        self.assertIn("phone", profile_without_phone.exception.messages)

    def test_staff_update_rejects_invalid_email_and_weak_password(self):
        payload = {
            "staff_id": 1,
            "name": "Staff",
            "email": "invalid",
            "phone": "1234567890",
            "exp": 3,
            "password": "password123",
        }
        with self.assertRaises(ValidationError) as error:
            StaffUpdateSchema().load(payload)
        self.assertIn("email", error.exception.messages)
        self.assertIn("password", error.exception.messages)

    def test_user_profile_rejects_weak_password(self):
        with self.assertRaises(ValidationError) as error:
            UserProfileUpdateSchema().load(
                {"phone": "1234567890", "password": "password123"}
            )
        self.assertIn("password", error.exception.messages)


class AppSecurityTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["JWT_SECRET_KEY"] = "test-key-with-at-least-thirty-two-bytes"
        self.client = self.app.test_client()

    def create_token(self, role, expires_delta=None):
        with self.app.app_context():
            return create_access_token(
                identity="1",
                additional_claims={"role": role},
                expires_delta=expires_delta,
            )

    def test_jwt_error_responses_are_json(self):
        missing = self.client.get("/api/admin/dashboard")
        invalid = self.client.get(
            "/api/admin/dashboard",
            headers={"Authorization": "Bearer not-a-token"},
        )
        self.assertEqual(missing.status_code, 401)
        self.assertEqual(
            missing.get_json()["error"], "Authorization token is required."
        )
        self.assertEqual(invalid.status_code, 401)
        self.assertEqual(invalid.get_json()["error"], "Invalid authorization token.")

    def test_expired_and_revoked_jwts_are_rejected(self):
        expired_token = self.create_token(
            "admin", expires_delta=timedelta(seconds=-1)
        )
        revoked_token = self.create_token("admin")
        expired = self.client.get(
            "/api/admin/dashboard",
            headers={"Authorization": f"Bearer {expired_token}"},
        )
        with patch("app.is_revoked", return_value=True):
            revoked = self.client.get(
                "/api/admin/dashboard",
                headers={"Authorization": f"Bearer {revoked_token}"},
            )
        self.assertEqual(expired.status_code, 401)
        self.assertEqual(
            expired.get_json()["error"], "Authorization token has expired."
        )
        self.assertEqual(revoked.status_code, 401)
        self.assertEqual(
            revoked.get_json()["error"], "Authorization token has been revoked."
        )

    def test_role_decorator_blocks_users_from_admin_api(self):
        token = self.create_token("trekker")
        with patch("app.is_revoked", return_value=False):
            response = self.client.get(
                "/api/admin/dashboard",
                headers={"Authorization": f"Bearer {token}"},
            )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(
            response.get_json()["error"],
            "You do not have permission to access this resource.",
        )

    def test_csrf_required_for_mutating_requests(self):
        response = self.client.post("/api/user/register", json={})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"], "CSRF validation failed.")

    def test_csrf_token_allows_request_to_reach_validation(self):
        token_response = self.client.get("/api/csrf-token")
        token = token_response.get_json()["csrf_token"]

        response = self.client.post(
            "/api/user/register",
            json={"email": "invalid"},
            headers={"X-CSRFToken": token},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("errors", response.get_json())

    def test_cors_allows_configured_frontend_origin_with_credentials(self):
        response = self.client.get(
            "/api/csrf-token", headers={"Origin": "http://localhost:5173"}
        )
        self.assertEqual(
            response.headers["Access-Control-Allow-Origin"],
            "http://localhost:5173",
        )
        self.assertEqual(response.headers["Access-Control-Allow-Credentials"], "true")

    def test_user_registration_persists_validated_data(self):
        original_database_uri = Config.SQLALCHEMY_DATABASE_URI
        Config.SQLALCHEMY_DATABASE_URI = "sqlite://"
        try:
            app = create_app()
            with app.app_context():
                db.create_all()
        finally:
            Config.SQLALCHEMY_DATABASE_URI = original_database_uri

        try:
            app.config["JWT_SECRET_KEY"] = "test-key-with-at-least-thirty-two-bytes"
            client = app.test_client()
            csrf_token = client.get("/api/csrf-token").get_json()["csrf_token"]
            response = client.post(
                "/api/user/register",
                json={
                    "name": "  Trekker ",
                    "username": " TREKKER ",
                    "email": " TREKKER@example.com ",
                    "phone": "1234567890",
                    "password": "Correct Horse Battery Staple 29!",
                },
                headers={"X-CSRFToken": csrf_token},
            )
            self.assertEqual(response.status_code, 201)
            with app.app_context():
                from models import User

                user = User.query.one()
                self.assertEqual(user.username, "trekker")
                self.assertEqual(user.email, "trekker@example.com")
                self.assertEqual(user.name, "Trekker")
                self.assertEqual(user.phone, "1234567890")
        finally:
            with app.app_context():
                db.session.remove()
                db.engine.dispose()

    def test_user_profile_update_changes_profile_fields(self):
        original_database_uri = Config.SQLALCHEMY_DATABASE_URI
        Config.SQLALCHEMY_DATABASE_URI = "sqlite://"
        try:
            app = create_app()
        finally:
            Config.SQLALCHEMY_DATABASE_URI = original_database_uri
        app.config["JWT_SECRET_KEY"] = "test-key-with-at-least-thirty-two-bytes"

        try:
            with app.app_context():
                db.create_all()
                user = User(
                    username="trekker",
                    email="trekker@example.com",
                    name="Old Name",
                    role=Roles.TREKKER,
                )
                user.set_password("Correct Horse Battery Staple 29!")
                db.session.add(user)
                db.session.commit()
                user_id = user.id
                access_token = create_access_token(
                    identity=str(user_id),
                    additional_claims={"role": Roles.TREKKER.value},
                )

            client = app.test_client()
            csrf_token = client.get("/api/csrf-token").get_json()["csrf_token"]
            with patch("app.is_revoked", return_value=False):
                profile_response = client.get(
                    "/api/user/profile",
                    headers={"Authorization": f"Bearer {access_token}"},
                )
                response = client.put(
                    "/api/user/profile",
                    json={
                        "name": "New Name",
                        "phone": "1234567890",
                        "password": "Another Correct Horse 47!",
                    },
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "X-CSRFToken": csrf_token,
                    },
                )

            self.assertEqual(profile_response.status_code, 200)
            self.assertEqual(
                profile_response.get_json()["profile"]["email"],
                "trekker@example.com",
            )
            self.assertEqual(response.status_code, 200)
            with app.app_context():
                user = db.session.get(User, user_id)
                self.assertEqual(user.name, "New Name")
                self.assertEqual(user.phone, "1234567890")
                self.assertTrue(user.check_password("Another Correct Horse 47!"))
        finally:
            with app.app_context():
                db.session.remove()
                db.engine.dispose()

    def test_admin_reports_return_booking_trends_and_popular_treks(self):
        original_database_uri = Config.SQLALCHEMY_DATABASE_URI
        Config.SQLALCHEMY_DATABASE_URI = "sqlite://"
        try:
            app = create_app()
        finally:
            Config.SQLALCHEMY_DATABASE_URI = original_database_uri
        app.config["JWT_SECRET_KEY"] = "test-key-with-at-least-thirty-two-bytes"

        try:
            with app.app_context():
                db.create_all()
                trekkers = [
                    User(
                        username=f"trekker{index}",
                        email=f"trekker{index}@example.com",
                        name=f"Trekker {index}",
                        role=Roles.TREKKER,
                    )
                    for index in (1, 2)
                ]
                for user in trekkers:
                    user.set_password("Test Password 49!")
                treks = [
                    Trek(
                        name=name,
                        location="India",
                        difficulty=Difficulties.EASY,
                        duration_days=1,
                        total_slots=10,
                        available_slots=10,
                        start_date=date.today(),
                        end_date=date.today(),
                        status=Trek_Status.OPEN,
                    )
                    for name in ("Popular Trek", "Other Trek")
                ]
                db.session.add_all(trekkers + treks)
                db.session.flush()
                now = datetime.now(timezone.utc).replace(tzinfo=None)
                db.session.add_all(
                    [
                        Booking(
                            user_id=trekkers[0].id,
                            trek_id=treks[0].id,
                            booking_date=now,
                            status=Booking_Status.BOOKED,
                        ),
                        Booking(
                            user_id=trekkers[0].id,
                            trek_id=treks[0].id,
                            booking_date=now,
                            status=Booking_Status.COMPLETED,
                        ),
                        Booking(
                            user_id=trekkers[1].id,
                            trek_id=treks[0].id,
                            booking_date=now,
                            status=Booking_Status.COMPLETED,
                        ),
                        Booking(
                            user_id=trekkers[1].id,
                            trek_id=treks[1].id,
                            booking_date=now,
                            status=Booking_Status.CANCELLED,
                        ),
                    ]
                )
                db.session.commit()
                token = create_access_token(
                    identity="1",
                    additional_claims={"role": Roles.ADMIN.value},
                )

            with patch("app.is_revoked", return_value=False):
                response = app.test_client().get(
                    "/api/admin/reports",
                    headers={"Authorization": f"Bearer {token}"},
                )

            payload = response.get_json()
            self.assertEqual(response.status_code, 200)
            self.assertEqual(payload["booking_trends"][-1]["bookings"], 4)
            self.assertEqual(payload["booking_trends"][-1]["participants"], 2)
            self.assertEqual(payload["popular_treks"][0]["name"], "Popular Trek")
            self.assertEqual(payload["popular_treks"][0]["participants"], 2)
        finally:
            with app.app_context():
                db.session.remove()
                db.engine.dispose()

if __name__ == "__main__":
    unittest.main()
