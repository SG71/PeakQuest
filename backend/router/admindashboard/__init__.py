from flask import Blueprint

admindashboard_bp = Blueprint("admindashboard", __name__, url_prefix="/api")
admindlogin_bp = Blueprint("admindlogin", __name__, url_prefix="/api")
adminlogout_bp = Blueprint("admindlogout", __name__, url_prefix="/api")
trekmanagement_bp = Blueprint("trekmanagement", __name__, url_prefix="/api")
usermanagement_bp = Blueprint("usermanagement", __name__, url_prefix="/api")
staffmanagement_bp = Blueprint("staffmanagement", __name__, url_prefix="/api")
bookingdata_bp = Blueprint("bookingdata", __name__, url_prefix="/api")
search_bp = Blueprint("search", __name__, url_prefix="/api")
reports_bp = Blueprint("reports", __name__, url_prefix="/api")
approvetrek_bp = Blueprint("approvetrek", __name__, url_prefix="/api")
userhistory_bp = Blueprint("userhistory", __name__, url_prefix="/api")

from . import admindashboard
from . import adminlogin
from . import adminlogout
from . import trekmanagement
from . import usermanagement
from . import staffmanagement   
from . import bookingdata
from . import search
from . import reports
from . import approvetrek
from . import userhistory