from flask import Blueprint

tools = Blueprint('tools', __name__)

from . import routes  # noqa: E402,F401
