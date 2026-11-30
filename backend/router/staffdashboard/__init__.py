from flask import Blueprint

staffdashboard_bp = Blueprint("staffdashboard", __name__, url_prefix="/api")
stafflogin_bp = Blueprint("stafflogin", __name__, url_prefix="/api")
stafflogout_bp = Blueprint("stafflogout", __name__, url_prefix="/api")
participants_bp = Blueprint("participants", __name__, url_prefix="/api")
slotupdate_bp = Blueprint("slotupdate", __name__, url_prefix="/api")
statusupdate_bp = Blueprint("updatetrekstatus", __name__, url_prefix="/api")
completebooking_bp = Blueprint("completebooking", __name__, url_prefix="/api")
completetrek_bp = Blueprint("completetrek", __name__, url_prefix="/api")

from . import staffdashboard
from . import stafflogin
from . import stafflogout
from . import participants
from . import slotupdate
from . import updatetrekstatus
from . import completebooking
from . import completetrek