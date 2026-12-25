from flask import Blueprint
from flask_restful import Api

attr_bp = Blueprint('attribute', __name__)
attr_api = Api(attr_bp)

from . import views