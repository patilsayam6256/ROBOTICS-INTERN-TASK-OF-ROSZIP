#!/usr/bin/env python3
"""
Flask Web Interface for ROS Code Checker and Simulation Runner
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import json
import zipfile
from werkzeug.utils import secure_filename
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'zip'}

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload and run checks."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file part'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Only ZIP files allowed'}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Import and run code checker
        from code_checker import ROSCodeChecker

        checker = ROSCodeChecker(filepath)
        text_report, json_report = checker.run_checks()

        return jsonify({
            'success': True,
            'check_status': json_report['status'],
            'text_report': text_report,
            'json_report': json_report,
            'filename': filename
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/simulate', methods=['POST'])
def simulate():
    """Trigger simulation."""
    try:
        data = request.json
        filename = data.get('filename')

        if not filename:
            return jsonify({'error': 'No filename provided'}), 400

        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404

        # Import and run simulation
        from simulation_runner import SimulationRunner

        runner = SimulationRunner(filepath)
        runner.setup_gazebo_environment()
        runner.create_gazebo_launch_file()
        runner.validate_simulation_setup()

        sim_result = runner.run_simulation()
        runner.save_simulation_logs(sim_result)

        report = runner.generate_simulation_report(sim_result)

        return jsonify({
            'success': True,
            'simulation_status': sim_result.get('status'),
            'simulation_report': report,
            'duration': sim_result.get('duration', 0),
            'object_moved': sim_result.get('object_moved', False),
            'target_reached': sim_result.get('target_reached', False),
            'logs': sim_result.get('logs', [])
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/status', methods=['GET'])
def status():
    """Get system status."""
    return jsonify({
        'status': 'running',
        'version': '1.0',
        'timestamp': __import__('time').strftime('%Y-%m-%d %H:%M:%S')
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
