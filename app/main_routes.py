from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Main dashboard page."""
    return render_template('index.html')

@main_bp.route('/upload')
def upload_page():
    """File upload page."""
    return render_template('upload.html')

@main_bp.route('/dashboard')
def dashboard():
    """Analysis dashboard page."""
    return render_template('dashboard.html')

@main_bp.route('/about')
def about():
    """About page."""
    return render_template('about.html')

@main_bp.route('/help')
def help_page():
    """Help and documentation page."""
    return render_template('help.html')