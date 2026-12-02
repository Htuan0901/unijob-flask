from flask import Blueprint

handbook = Blueprint('handbook', __name__)

from . import routes  # noqa: E402,F401
