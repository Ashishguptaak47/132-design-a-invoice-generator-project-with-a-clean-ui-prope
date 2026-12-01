import pytest
from main import create_app
from database import db, Client, Invoice

@pytest.fixture
def app():
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'WTF_CSRF_ENABLED': False
    })
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_dashboard(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Dashboard' in response.data

def test_create_client(client):
    response = client.post('/clients', data={
        'name': 'Acme Corp',
        'email': 'acme@example.com',
        'phone': '1234567890',
        'address': '123 Main St'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Acme Corp' in response.data

def test_create_invoice_and_pdf(client, app):
    # First add a client
    with app.app_context():
        c = Client(name="Test Client", email="test@example.com")
        db.session.add(c)
        db.session.commit()
        client_id = c.id

    # Post invoice creation
    response = client.post('/invoices/new', data={
        'client_id': client_id,
        'issue_date': '2023-10-01',
        'due_date': '2023-10-15',
        'tax_rate': '10',
        'discount': '5',
        'notes': 'Test invoice notes',
        'description[]': ['Consulting Services'],
        'quantity[]': ['2'],
        'unit_price[]': ['100.00']
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Consulting Services' in response.data

    # Verify invoice PDF download
    with app.app_context():
        inv = Invoice.query.first()
        assert inv is not None
        assert inv.total_amount == 215.0 # (200 + 20 tax - 5 discount)
        inv_id = inv.id

    pdf_resp = client.get(f'/invoices/{inv_id}/pdf')
    assert pdf_resp.status_code == 200
    assert pdf_resp.mimetype == 'application/pdf'
