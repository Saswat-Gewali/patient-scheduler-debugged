"""Shared pytest fixtures.

Each test gets a fresh in-memory SQLite database, so the tests never touch
db/appointments.db and never depend on seeded data.
"""
import os
import sys

import pytest
from flask import Flask

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from extensions import db
from models import Doctor, Patient
from routes.appointments import appointments_bp
from routes.doctors import doctors_bp


@pytest.fixture
def app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['TESTING'] = True
    db.init_app(app)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(doctors_bp)
    with app.app_context():
        db.create_all()
        db.session.add(Doctor(name='Dr. Sarah Chen', department='Cardiology'))
        db.session.add(Patient(name='Alice Thompson', dob='1985-03-12', nhs_number='NHS-001'))
        db.session.commit()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def appointment_payload():
    """Minimum valid body for POST /appointments, with no due_date."""
    return {
        'patient_id': 1,
        'doctor_id': 1,
        'start_time': '2031-03-01T09:00:00',
        'end_time': '2031-03-01T09:30:00',
    }
