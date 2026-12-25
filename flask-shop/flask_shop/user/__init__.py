from flask import Blueprint
from flask_restful import Api


# Create a Blueprint for the user module
user_bp = Blueprint('user', __name__, url_prefix='/user')

# Create an Api instance for the user module
user_api = Api(user_bp)

# Import the views for the user module
from . import views
