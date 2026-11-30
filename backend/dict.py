def trek_to_dict(trek):
    return {
        "id": trek.id,
        "name": trek.name,
        "location": trek.location,
        "description": trek.description,
        "difficulty": trek.difficulty.value,
        "duration_days": trek.duration_days,
        "total_slots": trek.total_slots,
        "available_slots": trek.available_slots,
        "start_date": trek.start_date.isoformat(),
        "end_date": trek.end_date.isoformat(),
        "status": trek.status.value,
        "price": float(trek.price),
        "assigned_staff_id": trek.assigned_staff_id
    }

def user_to_dict(self):
    return {
        "id": self.id,
        "username": self.username,
        "email": self.email,
        "name": self.name,
        "phone": self.phone,
        "role": self.role.value,
        "status": self.status.value
    }

def booking_to_dict(self):
    return {
        "id": self.id,
        "user_id": self.user_id,
        "trek_id": self.trek_id,
        "booking_date": self.booking_date.isoformat() if self.booking_date else None,
        "status": self.status.value,
        "cancelled_at": self.cancelled_at.isoformat() if self.cancelled_at else None,
        "completed_at": self.completed_at.isoformat() if self.completed_at else None
    }

def staff_to_dict(self):
    return {
        "id": self.id,
        "user_id": self.user_id,
        "experience_years": self.experience_years
    }