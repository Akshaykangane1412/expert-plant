import os

class Config:
    SECRET_KEY = 'expertplantsecret'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///expertplant.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = 'static/uploads'
    ADMIN_CODE = 'ADMIN@2026'  # Secret code for admin registration