from marshmallow import ValidationError, fields, pre_load, validate
from zxcvbn import zxcvbn
from extension import ma

def validate_password_strength(password):
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters long.")
    if zxcvbn(password)["score"] < 3:
        raise ValidationError("Password is too weak. Use a less predictable password.")

def validate_optional_password(password):
    if password not in ("", None):
        validate_password_strength(password)

class InputSchema(ma.Schema):
    @pre_load
    def normalize_text_fields(self, data, **kwargs):
        if not isinstance(data, dict):
            return data
        data = data.copy()
        for key in ("email", "username", "name", "phone"):
            if isinstance(data.get(key), str):
                data[key] = data[key].strip()
                if key in ("email", "username"):
                    data[key] = data[key].lower()
                elif key == "phone" and not data[key]:
                    data[key] = None
        return data

class CredentialsSchema(InputSchema):
    email = fields.Email(required=True, validate=validate.Length(max=120))
    password = fields.String(required=True, validate=validate.Length(min=1))

class UserRegistrationSchema(InputSchema):
    name = fields.String(required=True, validate=validate.Length(min=1, max=100))
    username = fields.String(required=True, validate=validate.Length(min=1, max=50))
    email = fields.Email(required=True, validate=validate.Length(max=120))
    phone = fields.String(required=True, validate=validate.Regexp(r"^[0-9]{10}$"))
    password = fields.String(
        required=True,
        validate=[validate.Length(max=128), validate_password_strength],
    )

class StaffCreateSchema(UserRegistrationSchema):
    experience_years = fields.Integer(
        required=True, data_key="exp", validate=validate.Range(min=0)
    )

class StaffUpdateSchema(InputSchema):
    staff_id = fields.Integer(required=True, validate=validate.Range(min=1))
    name = fields.String(required=True, validate=validate.Length(min=1, max=100))
    email = fields.Email(required=True, validate=validate.Length(max=120))
    phone = fields.String(required=True, validate=validate.Regexp(r"^[0-9]{10}$"))
    experience_years = fields.Integer(
        required=True, data_key="exp", validate=validate.Range(min=0)
    )
    password = fields.String(
        allow_none=True,
        load_default="",
        validate=[validate.Length(max=128), validate_optional_password],
    )

class UserProfileUpdateSchema(InputSchema):
    name = fields.String(validate=validate.Length(min=1, max=100))
    phone = fields.String(required=True, validate=validate.Regexp(r"^[0-9]{10}$"))
    password = fields.String(
        allow_none=True,
        validate=[validate.Length(max=128), validate_optional_password],
    )

def load_schema(schema, payload):
    try:
        return schema.load(payload), None
    except ValidationError as error:
        return None, error.messages
