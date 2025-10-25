from flask import Flask, render_template, request, jsonify
import os
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
from doc_processor import DocumentProcessor
from gemini_handler import GeminiHandler
from dataB import Database

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'docx', 'txt'}

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize components
db = Database()
gemini = GeminiHandler(os.getenv('GEMINI_API_KEY'))
doc_processor = DocumentProcessor()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_essay():
    """Handle essay and optional rubric upload."""
    try:
        # Check for essay file
        if 'essay' not in request.files:
            return jsonify({'error': 'No essay file provided'}), 400
        
        essay_file = request.files['essay']
        
        if essay_file.filename == '':
            return jsonify({'error': 'No essay file selected'}), 400
        
        if not allowed_file(essay_file.filename):
            return jsonify({'error': 'Essay must be .docx or .txt file'}), 400
        
        # Save and process essay
        essay_filename = secure_filename(essay_file.filename)
        essay_path = os.path.join(app.config['UPLOAD_FOLDER'], essay_filename)
        essay_file.save(essay_path)
        
        essay_text = doc_processor.extract_text_from_docx(essay_path) if essay_path.endswith('.docx') else open(essay_path, 'r', encoding='utf-8').read()
        
        # Process rubric if provided
        rubric_text = None
        if 'rubric' in request.files:
            rubric_file = request.files['rubric']
            if rubric_file.filename != '' and allowed_file(rubric_file.filename):
                rubric_filename = secure_filename(rubric_file.filename)
                rubric_path = os.path.join(app.config['UPLOAD_FOLDER'], rubric_filename)
                rubric_file.save(rubric_path)
                rubric_text = doc_processor.extract_rubric(rubric_path)
                os.remove(rubric_path)  # Clean up
        
        # Create session
        session_id = db.create_session(essay_text, rubric_text)
        
        # Get initial feedback
        feedback = gemini.get_initial_feedback(essay_text, rubric_text)
        
        # Save feedback to conversation history
        db.add_message(session_id, 'assistant', feedback)
        
        # Clean up essay file
        os.remove(essay_path)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'feedback': feedback
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages."""
    try:
        data = request.json
        user_message = data.get('message')
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Get current session
        session = db.get_current_session()
        
        if not session:
            return jsonify({'error': 'No active session. Please upload an essay first.'}), 400
        
        session_id = session['id']
        
        # Save user message
        db.add_message(session_id, 'user', user_message)
        
        # Get conversation history
        history = db.get_conversation_history(session_id)
        
        # Get AI response
        response = gemini.continue_conversation(
            user_message,
            history[:-1],  # Exclude the message we just added
            session['essay_text'],
            session['rubric_text']
        )
        
        # Save AI response
        db.add_message(session_id, 'assistant', response)
        
        return jsonify({
            'success': True,
            'response': response
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/session', methods=['GET'])
def get_session():
    """Get current session information."""
    try:
        session = db.get_current_session()
        
        if not session:
            return jsonify({'session': None})
        
        history = db.get_conversation_history(session['id'])
        
        return jsonify({
            'session': {
                'id': session['id'],
                'has_rubric': session['rubric_text'] is not None,
                'created_at': session['created_at']
            },
            'history': history
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/clear', methods=['POST'])
def clear_session():
    """Clear all data (for testing purposes)."""
    try:
        db.clear_all_data()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Validate API key on startup
    if not gemini.validate_api_key():
        print("ERROR: Invalid or missing Gemini API key. Please check your .env file.")
        exit(1)
    
    print("Starting Essay Grader Assistant...")
    print("Navigate to http://localhost:5000 in your browser")
    app.run(debug=True, port=5000)