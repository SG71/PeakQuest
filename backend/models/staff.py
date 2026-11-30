from extension import db

class Staff(db.Model):
    __tablename__ = "staff"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    experience_years = db.Column(db.Integer, default=0, nullable=False)
    # Staff -> User
    user = db.relationship("User", back_populates="staff_profile")
    # Staff -> Treks
    treks = db.relationship("Trek", back_populates="staff")

