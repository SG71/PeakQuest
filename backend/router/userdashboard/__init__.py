from flask import Blueprint

userdashboard_bp = Blueprint("userdashboard", __name__, url_prefix="/api")
userlogin_bp = Blueprint("userlogin", __name__, url_prefix="/api")
userregistration_bp = Blueprint("userregistration", __name__, url_prefix="/api")
userlogout_bp = Blueprint("userlogout", __name__, url_prefix="/api")
updateprofile_bp = Blueprint("updateprofile", __name__, url_prefix="/api")
availabletrek_bp = Blueprint("availabletrek", __name__, url_prefix="/api")
booktrek_bp = Blueprint("booktrek", __name__, url_prefix="/api")
cancel_bp = Blueprint("cancel", __name__, url_prefix="/api")
historyexport_bp = Blueprint("historyexport", __name__, url_prefix="/api")

from . import userdashboard
from . import userlogin
from . import registration
from . import userlogout
from . import updateprofile
from . import availabletrek
from . import booktrek
from . import cancel
from . import historyexport