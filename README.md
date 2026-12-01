# Professional Invoice Generator

A full-featured, lightweight Invoice Generator application built with Python, Flask, SQLite, and ReportLab. It features a clean, responsive web interface for managing clients, generating customizable invoices, tracking payment statuses, and exporting high-quality PDF invoices.

## Features
- 📊 **Dashboard Summary**: Overview of total revenue, paid, and pending invoices.
- 👤 **Client Management**: Create and track clients and their billing details.
- 📄 **Invoice Builder**: Dynamic line items, subtotal, tax calculation, discount, and due date management.
- 📥 **PDF Export**: Generate crisp, professional PDF invoices using ReportLab.
- 🏷️ **Status Tracking**: Easily toggle between `Draft`, `Pending`, `Paid`, and `Cancelled` statuses.
- 🎨 **Modern UI**: Responsive design with clean typography and UI components.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python main.py
```
Open your browser and navigate to `http://127.0.0.1:5000`.

### 3. Run Tests
```bash
pytest
```
