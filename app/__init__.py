import os
from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from config import Config
load_dotenv()
db=SQLAlchemy(); login_manager=LoginManager()
login_manager.login_view='auth.login'
def create_app():
    app=Flask(__name__); app.config.from_object(Config)
    os.makedirs(app.config['UPLOAD_FOLDER'],exist_ok=True); os.makedirs('instance',exist_ok=True)
    db.init_app(app); login_manager.init_app(app)
    from app.models import User,Document
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    app.register_blueprint(auth_bp); app.register_blueprint(dashboard_bp)
    with app.app_context(): db.create_all()
    return app
@login_manager.user_loader
def load_user(uid):
    from app.models import User
    return db.session.get(User,int(uid))
