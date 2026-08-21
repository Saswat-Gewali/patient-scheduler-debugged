"""Tests for the optional due_date field on appointments."""
import pytest

from models import Appointment


def test_create_with_valid_due_date_stores_and_returns_it(client, app, appointment_payload):
    payload = {**appointment_payload, 'due_date': '2031-04-15'}

    response = client.post('/appointments', json=payload)

    assert response.status_code == 201
    body = response.get_json()
    assert body['data']['due_date'] == '2031-04-15'
    assert body['error'] is None
    with app.app_context():
        stored = Appointment.query.get(body['data']['id'])
        assert stored.due_date.isoformat() == '2031-04-15'


def test_create_without_due_date_succeeds_and_returns_null(client, app, appointment_payload):
    response = client.post('/appointments', json=appointment_payload)

    assert response.status_code == 201
    body = response.get_json()
    assert 'due_date' in body['data']
    assert body['data']['due_date'] is None
    with app.app_context():
        stored = Appointment.query.get(body['data']['id'])
        assert stored.due_date is None


@pytest.mark.parametrize('bad_due_date', [
    '15/04/2031',            # wrong order, wrong separator
    'not-a-date',            # not a date at all
    '2031-13-45',            # well-formed but out of range
    '2031-04-15T09:00:00',   # a datetime, not a date
    '',                      # empty string
    12345,                   # not a string
])
def test_create_with_malformed_due_date_returns_400(client, app, appointment_payload, bad_due_date):
    payload = {**appointment_payload, 'due_date': bad_due_date}

    response = client.post('/appointments', json=payload)

    assert response.status_code == 400
    body = response.get_json()
    assert body['status'] == 400
    assert body['data'] is None
    assert 'due_date' in body['error']
    with app.app_context():
        assert Appointment.query.count() == 0
