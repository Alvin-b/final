from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_migrate import Migrate

db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()

def create_app(config_name='development'):
    app = Flask(__name__)

    # Load configuration
    if config_name == 'production':
        from app.config import ProductionConfig
        app.config.from_object(ProductionConfig)
    else:
        from app.config import DevelopmentConfig
        app.config.from_object(DevelopmentConfig)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    CORS(app)

    # Register blueprints
    from app.routes import auth, users, plans, payments, dashboard, captive_portal, accounting, health, hotspot, admin
    app.register_blueprint(auth.bp)
    app.register_blueprint(users.bp)
    app.register_blueprint(plans.bp)
    app.register_blueprint(payments.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(captive_portal.bp)
    app.register_blueprint(accounting.bp)
    app.register_blueprint(health.bp)
    app.register_blueprint(hotspot.bp)
    app.register_blueprint(admin.bp)

    with app.app_context():
        db.create_all()

    return app
