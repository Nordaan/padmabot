from flask import Flask, render_template, request, jsonify, send_file
from chatbot import chatbot
import time
from datetime import datetime
import os
import threading
import json

app = Flask(__name__)

# Global flag to track if chatbot is initialized
chatbot_initialized = False
init_lock = threading.Lock()

def initialize_chatbot():
    """Initialize the chatbot (thread-safe)"""
    global chatbot_initialized
    with init_lock:
        if not chatbot_initialized:
            try:
                print("Initializing chatbot...")
                # Create necessary directories
                os.makedirs("static", exist_ok=True)
                os.makedirs("reports", exist_ok=True)
                
                if chatbot.train():
                    print("Chatbot trained successfully")
                    chatbot_initialized = True
                else:
                    print(" Chatbot training failed")
            except Exception as e:
                print(f"Initialization error: {e}")

@app.before_request
def before_request_handler():
    """Initialize chatbot before the first request"""
    if not chatbot_initialized:
        initialize_chatbot()

@app.route("/")
def home():
    """Directly serve the chat interface - NO LOGIN REQUIRED"""
    # Check if learning curve image exists
    learning_curve_exists = os.path.exists("static/learning_curve_latest.png")
    return render_template("index.html", learning_curve_exists=learning_curve_exists)

@app.route("/get")
def get_bot_response():
    """Handle chat requests"""
    user_text = request.args.get('msg', '').strip()
    
    if not user_text:
        return jsonify(response="Please enter a message")
    
    try:
        response, response_time = chatbot.get_response(user_text)
        return jsonify(response=response)
    except Exception as e:
        return jsonify(response=f"Error: {str(e)}")

@app.route("/about")
def about():
    """About page - optional"""
    return render_template("about.html")

@app.route("/training-stats")
def training_stats():
    """Display training statistics and learning curve"""
    try:
        # Load latest training report
        report_path = "reports/training_report_latest.json"
        if os.path.exists(report_path):
            with open(report_path, 'r') as f:
                training_report = json.load(f)
        else:
            training_report = None
        
        learning_curve_exists = os.path.exists("static/learning_curve_latest.png")
        
        return render_template("training_stats.html", 
                             report=training_report,
                             learning_curve_exists=learning_curve_exists)
    except Exception as e:
        return f"Error loading training stats: {str(e)}"

@app.route("/learning-curve")
def get_learning_curve():
    """Serve the learning curve image"""
    try:
        return send_file("static/learning_curve_latest.png", mimetype='image/png')
    except Exception as e:
        return "Learning curve not available", 404

@app.route("/training-report")
def get_training_report():
    """Serve the latest training report"""
    try:
        return send_file("reports/training_report_latest.json", 
                        mimetype='application/json',
                        as_attachment=True,
                        download_name='training_report.json')
    except Exception as e:
        return "Training report not available", 404

@app.route("/retrain", methods=['POST'])
def retrain_chatbot():
    """Admin function to retrain chatbot with accuracy tracking"""
    try:
        success = chatbot.train()
        if success:
            # Get the latest accuracy
            latest_accuracy = chatbot.accuracy_scores[-1] if chatbot.accuracy_scores else 0
            return jsonify(
                success=True, 
                message=f"Retraining completed with {latest_accuracy:.2f}% accuracy",
                accuracy=latest_accuracy
            )
        else:
            return jsonify(success=False, error="Retraining failed")
    except Exception as e:
        return jsonify(success=False, error=str(e))

if __name__ == "__main__":
    # Create necessary directories
    os.makedirs("static", exist_ok=True)
    os.makedirs("reports", exist_ok=True)
    
    # Initialize chatbot when the app starts
    initialize_chatbot()
    print("Starting Flask application...")
    print("Chatbot accessible at: http://localhost:5000")
    print("Training stats at: http://localhost:5000/training-stats")
    print("No login required - open access for all users!")
    app.run(host='0.0.0.0', port=5000, debug=True)
    