from flask import Blueprint

resume = Blueprint('resume', __name__)

from . import routes  # noqa: E402,F401
