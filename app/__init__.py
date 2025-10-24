from flask import Flask
import os

app = Flask(__name__)

# Set a default environment if not set
if 'ENV' not in os.environ:
    os.environ['ENV'] = 'development'

# Load configuration based on environment
if os.environ['ENV'] == "production":
    app.config.from_object("config.ProductionConfig")
elif os.environ['ENV'] == "testing":
    app.config.from_object("config.TestingConfig")
else:
    app.config.from_object("config.DevelopmentConfig")

app.config['SECRET_KEY'] = 'super-secret'

from app import views
