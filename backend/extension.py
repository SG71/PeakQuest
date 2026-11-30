from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_marshmallow import Marshmallow
from flask_wtf.csrf import CSRFProtect
import redis
from config import Config

db = SQLAlchemy()
jwt = JWTManager()
ma = Marshmallow()
csrf = CSRFProtect()
redis_client = redis.Redis.from_url(Config.REDIS_URL, decode_responses=True)