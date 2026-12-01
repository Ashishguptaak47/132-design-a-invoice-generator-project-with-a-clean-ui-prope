import os
import uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from database import db, Client, Invoice, InvoiceItem
from pdf_generator import generate_pdf

def create_app(test_config=None):
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'invoice-secret-key-12345'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///invoices.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.route('/')
    def dashboard():
        clients_count = Client.query.count()
        invoices = Invoice.query.order_by(Invoice.created_at.desc()).all()
        total_revenue = sum(inv.total_amount for inv in invoices if inv.status == 'Paid')
        pending_amount = sum(inv.total_amount for inv in invoices if inv.status == 'Pending')
        return render_template('dashboard.html', 
                               clients_count=clients_count,
                               invoices=invoices[:5],
                               total_invoices=len(invoices),
                               total_revenue=total_revenue,
                               pending_amount=pending_amount)

    @app.route('/clients', methods=['GET', 'POST'])
    def clients():
        if request.method == 'POST':
            name = request.form.get('name')
            email = request.form.get('email')
            phone = request.form.get('phone')
            address = request.form.get('address')
            
            if name and email:
                client = Client(name=name, email=email, phone=phone, address=address)
                db.session.add(client)
                db.session.commit()
                flash('Client added successfully!', 'success')
                return redirect(url_for('clients'))
            else:
                flash('Name and Email are required.', 'danger')
                
        clients_list = Client.query.order_by(Client.created_at.desc()).all()
        return render_template('clients.html', clients=clients_list)

    @app.route('/invoices')
    def invoices():
        status_filter = request.args.get('status')
        query = Invoice.query
        if status_filter:
            query = query.filter_by(status=status_filter)
        invoices_list = query.order_by(Invoice.created_at.desc()).all()
        return render_template('invoices.html', invoices=invoices_list, current_filter=status_filter)

    @app.route('/invoices/new', methods=['GET', 'POST'])
    def create_invoice():
        clients_list = Client.query.all()
        if request.method == 'POST':
            client_id = request.form.get('client_id')
            issue_date = request.form.get('issue_date')
            due_date = request.form.get('due_date')
            tax_rate = float(request.form.get('tax_rate', 0.0))
            discount = float(request.form.get('discount', 0.0))
            notes = request.form.get('notes')
            
            descriptions = request.form.getlist('description[]')
            quantities = request.form.getlist('quantity[]')
            unit_prices = request.form.getlist('unit_price[]')
            
            if not client_id or not descriptions:
                flash('Please fill in required fields and at least one item.', 'danger')
                return redirect(url_for('create_invoice'))
                
            inv_num = f"INV-{uuid.uuid4().hex[:6].upper()}"
            subtotal = 0.0
            items = []
            
            for desc, qty_str, price_str in zip(descriptions, quantities, unit_prices):
                if not desc.strip():
                    continue
                qty = int(qty_str) if qty_str else 1
                price = float(price_str) if price_str else 0.0
                amt = qty * price
                subtotal += amt
                items.append(InvoiceItem(description=desc, quantity=qty, unit_price=price, amount=amt))
                
            tax_amount = (subtotal * tax_rate) / 100.0
            total_amount = max(0.0, subtotal + tax_amount - discount)
            
            invoice = Invoice(
                invoice_number=inv_num,
                client_id=int(client_id),
                issue_date=issue_date,
                due_date=due_date,
                tax_rate=tax_rate,
                discount=discount,
                subtotal=subtotal,
                tax_amount=tax_amount,
                total_amount=total_amount,
                notes=notes,
                items=items
            )
            
            db.session.add(invoice)
            db.session.commit()
            flash(f'Invoice {inv_num} created successfully!', 'success')
            return redirect(url_for('view_invoice', invoice_id=invoice.id))
            
        today = datetime.now().strftime('%Y-%m-%d')
        return render_template('create_invoice.html', clients=clients_list, today=today)

    @app.route('/invoices/<int:invoice_id>')
    def view_invoice(invoice_id):
        invoice = Invoice.query.get_or_404(invoice_id)
        return render_template('invoice_detail.html', invoice=invoice)

    @app.route('/invoices/<int:invoice_id>/status', methods=['POST'])
    def update_status(invoice_id):
        invoice = Invoice.query.get_or_404(invoice_id)
        status = request.form.get('status')
        if status in ['Draft', 'Pending', 'Paid', 'Cancelled']:
            invoice.status = status
            db.session.commit()
            flash(f'Invoice status updated to {status}.', 'success')
        return redirect(url_for('view_invoice', invoice_id=invoice.id))

    @app.route('/invoices/<int:invoice_id>/pdf')
    def download_pdf(invoice_id):
        invoice = Invoice.query.get_or_404(invoice_id)
        pdf_buffer = generate_pdf(invoice)
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"{invoice.invoice_number}.pdf"
        )

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
