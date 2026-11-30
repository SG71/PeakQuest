from flask import Flask, jsonify
from flask_cors import CORS
from flask_wtf.csrf import CSRFError, generate_csrf
from config import Config
from extension import csrf, db, jwt, ma
from router.token.token_management import is_revoked, refresh_bp
from router.admindashboard import (
    admindashboard_bp,
    admindlogin_bp,
    adminlogout_bp,
    trekmanagement_bp,
    usermanagement_bp,
    staffmanagement_bp,
    bookingdata_bp,
    search_bp,
    reports_bp,
    approvetrek_bp,
    userhistory_bp,
)

from router.staffdashboard import (
    staffdashboard_bp,
    stafflogin_bp,
    stafflogout_bp,
    participants_bp,
    slotupdate_bp,
    statusupdate_bp,
    completebooking_bp,
    completetrek_bp,
)

from router.userdashboard import (
    userdashboard_bp,
    userlogin_bp,
    userregistration_bp,
    userlogout_bp,
    updateprofile_bp,
    availabletrek_bp,
    booktrek_bp,
    cancel_bp,
    historyexport_bp,
)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(
        app,
        origins=Config.CORS_ORIGINS,
        supports_credentials=True,
        allow_headers=["Authorization", "Content-Type", "X-CSRFToken"],
    )
    db.init_app(app)
    jwt.init_app(app)
    ma.init_app(app)
    csrf.init_app(app)

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        return jsonify(error="CSRF validation failed.", message=error.description), 400

    @app.get("/api/csrf-token")
    def get_csrf_token():
        return jsonify(csrf_token=generate_csrf())

    @jwt.token_in_blocklist_loader
    def check_revoked(jwt_header, jwt_payload):
        return is_revoked(jwt_payload["jti"])

    @jwt.unauthorized_loader
    def handle_missing_token(reason):
        return jsonify(error="Authorization token is required.", message=reason), 401

    @jwt.invalid_token_loader
    def handle_invalid_token(reason):
        return jsonify(error="Invalid authorization token.", message=reason), 401

    @jwt.expired_token_loader
    def handle_expired_token(jwt_header, jwt_payload):
        return jsonify(error="Authorization token has expired."), 401

    @jwt.revoked_token_loader
    def handle_revoked_token(jwt_header, jwt_payload):
        return jsonify(error="Authorization token has been revoked."), 401

    @jwt.needs_fresh_token_loader
    def handle_non_fresh_token(jwt_header, jwt_payload):
        return jsonify(error="A fresh authorization token is required."), 401

    @jwt.token_verification_failed_loader
    def handle_token_verification_failure(jwt_header, jwt_payload):
        return jsonify(error="Authorization token verification failed."), 401

    app.register_blueprint(admindashboard_bp)
    app.register_blueprint(admindlogin_bp)
    app.register_blueprint(adminlogout_bp)
    app.register_blueprint(trekmanagement_bp)
    app.register_blueprint(usermanagement_bp)
    app.register_blueprint(staffmanagement_bp)
    app.register_blueprint(bookingdata_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(approvetrek_bp)
    app.register_blueprint(userhistory_bp)

    app.register_blueprint(staffdashboard_bp)
    app.register_blueprint(stafflogin_bp)
    app.register_blueprint(stafflogout_bp)
    app.register_blueprint(participants_bp)
    app.register_blueprint(slotupdate_bp)
    app.register_blueprint(statusupdate_bp)
    app.register_blueprint(completebooking_bp)
    app.register_blueprint(completetrek_bp)

    app.register_blueprint(userdashboard_bp)
    app.register_blueprint(refresh_bp)
    app.register_blueprint(userlogin_bp)
    app.register_blueprint(userregistration_bp)
    app.register_blueprint(userlogout_bp)
    app.register_blueprint(updateprofile_bp)
    app.register_blueprint(availabletrek_bp)
    app.register_blueprint(booktrek_bp)
    app.register_blueprint(cancel_bp)
    app.register_blueprint(historyexport_bp)
    
    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)