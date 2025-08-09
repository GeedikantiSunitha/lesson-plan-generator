from flask import Flask, render_template, request, jsonify, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import json
from lesson_plan_generator import LessonPlanGenerator
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_EXTENSIONS = {'pdf'}

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize lesson plan generator
generator = LessonPlanGenerator()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page with upload form"""
    return render_template('index.html', branches=generator.engineering_branches.keys())

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and lesson plan generation"""
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': 'Invalid file type. Please upload a PDF file.'})
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Get form parameters
        start_date = request.form.get('start_date')
        topics_per_day = int(request.form.get('topics_per_day', 2))
        hours_per_topic = int(request.form.get('hours_per_topic', 1))
        branch = request.form.get('branch', 'Computer Science')
        
        # Generate output filename
        output_filename = f"lesson_plan_{timestamp}.xlsx"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
        
        # Generate lesson plan
        result = generator.generate_lesson_plan_from_pdf(
            pdf_path=filepath,
            output_excel=output_path,
            start_date=start_date,
            topics_per_day=topics_per_day,
            hours_per_topic=hours_per_topic
        )
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': 'Lesson plan generated successfully!',
                'file_path': output_filename,
                'summary': result['summary']
            })
        else:
            return jsonify({'success': False, 'error': result['error']})
            
    except Exception as e:
        logger.error(f"Error processing upload: {e}")
        return jsonify({'success': False, 'error': f'An error occurred: {str(e)}'})

@app.route('/download/<filename>')
def download_file(filename):
    """Download generated lesson plan"""
    try:
        return send_file(
            os.path.join(app.config['OUTPUT_FOLDER'], filename),
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        logger.error(f"Error downloading file: {e}")
        return jsonify({'success': False, 'error': 'File not found'})

@app.route('/sample/<branch>')
def generate_sample(branch):
    """Generate sample lesson plan for a specific branch"""
    try:
        if branch not in generator.engineering_branches:
            branch = 'Computer Science'
        
        # Generate sample lesson plan
        df = generator.create_sample_lesson_plan(branch)
        
        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"sample_lesson_plan_{branch}_{timestamp}.xlsx"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
        df.to_excel(output_path, index=False, engine='openpyxl')
        
        return jsonify({
            'success': True,
            'message': f'Sample lesson plan for {branch} generated successfully!',
            'file_path': output_filename,
            'summary': {
                'total_topics': int(len(df)),
                'total_weeks': int(df['Week'].max()) if not df.empty else 0,
                'total_hours': int(df['Hours'].sum()) if not df.empty else 0,
                'units': list(set(df['Unit'].tolist())),
                'start_date': str(df['Date'].iloc[0]) if not df.empty else None,
                'end_date': str(df['Date'].iloc[-1]) if not df.empty else None
            }
        })
        
    except Exception as e:
        logger.error(f"Error generating sample: {e}")
        return jsonify({'success': False, 'error': f'An error occurred: {str(e)}'})

@app.route('/api/branches')
def get_branches():
    """API endpoint to get available engineering branches"""
    return jsonify({
        'branches': list(generator.engineering_branches.keys()),
        'subjects': generator.engineering_branches
    })

@app.errorhandler(413)
def too_large(e):
    return jsonify({'success': False, 'error': 'File too large. Maximum size is 16MB.'}), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({'success': False, 'error': 'Page not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
