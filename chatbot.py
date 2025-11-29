import json
import random
import time
import numpy as np
from chatterbot import ChatBot
from chatterbot.trainers import ListTrainer
from chatterbot.comparisons import LevenshteinDistance
from chatterbot.response_selection import get_first_response
import warnings
import os
import matplotlib
warnings.filterwarnings("ignore")

class CollegeChatbot:
    def __init__(self):
        self.chatbot = ChatBot(
            'College_Bot',
            storage_adapter='chatterbot.storage.SQLStorageAdapter',
            database_uri='sqlite:///database.sqlite3',
            logic_adapters=[
                {
                    'import_path': 'chatterbot.logic.BestMatch',
                    'default_response': "I'm sorry, I don't understand. Please try again or ask about "
                    "college admissions, courses, facilities, or other college-related topics.",
                    'maximum_similarity_threshold': 0.75,  
                    'statement_comparison_function': LevenshteinDistance,
                    'response_selection_method': get_first_response
                }
            ],
            preprocessors=[
                'chatterbot.preprocessors.clean_whitespace',
                'chatterbot.preprocessors.unescape_html'
            ],
            read_only=False  
        )
        self.training_data = []
        self.load_dataset()
        
    def load_dataset(self):
        """Load and prepare training data from intents.json"""
        try:
            with open('intents.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print(f"Loaded {len(data['intents'])} intents from dataset")
            
            # Create conversation pairs for better training
            for intent in data['intents']:
                for pattern in intent['patterns']:
                    for response in intent['responses']:
                        # Add pattern-response pair
                        self.training_data.append(pattern)
                        self.training_data.append(response)
                    
            print(f"Prepared {len(self.training_data)//2} training pairs")
                    
        except Exception as e:
            print(f"Error loading dataset: {e}")
            # Fallback training data
            self.training_data = [
                "Hello", "Hi there! How can I help with your college inquiry?",
                "Hi", "Hello! Welcome to our Padmabot.",
                "What courses do you offer?", "We offer BIT, BCA, BABHM, BBA.",
                "Thank you", "You're welcome! Is there anything else you'd like to know?"
            ]
    
    def train(self):
        """Train the chatbot with improved method"""
        try:
            print("Starting chatbot training...")
            
            # First, clear any previous training
            self.chatbot.storage.drop()
            
            trainer = ListTrainer(self.chatbot)
            
            # Train with conversation pairs
            for i in range(0, len(self.training_data), 2):
                if i + 1 < len(self.training_data):
                    question = self.training_data[i]
                    answer = self.training_data[i + 1]
                    
                    # Train this specific pair
                    trainer.train([question, answer])
                    
                    if (i // 2) % 50 == 0:  # Print progress every 50 pairs
                        print(f"Trained {i//2 + 1}/{len(self.training_data)//2} pairs")
            
            print("Chatbot training completed successfully!")
            return True
        except Exception as e:
            print(f"Training error: {e}")
            return False
    
    def get_response(self, user_input):
        """Get response from chatbot with improved logic"""
        start_time = time.time()
        try:
            # Preprocess input
            user_input = user_input.strip().lower()
            
            # Get response from chatbot
            response = str(self.chatbot.get_response(user_input))
            response_time = time.time() - start_time
            
   
            if (response.lower() == user_input.lower() or 
                len(response) < 3 or 
                response.startswith("I'm sorry")):
                # Try to get a better response or use fallback
                response = self.get_fallback_response(user_input)
            
            print(f"Query: '{user_input}' -> Response: '{response}' (Time: {response_time:.3f}s)")
            return response, response_time
            
        except Exception as e:
            error_msg = f"I'm having trouble understanding. Could you rephrase your question about college admissions, courses, or facilities?"
            response_time = time.time() - start_time
            print(f"Error processing '{user_input}': {e}")
            return error_msg, response_time
    
    def get_fallback_response(self, user_input):
        """Provide better fallback responses"""
        user_input = user_input.lower()
        
        # Keyword-based fallback responses
        if any(word in user_input for word in ['course', 'program', 'study']):
            return "We offer various courses including BIT, BCA, BABHM, BBA. Which specific course are you interested in?"
        
        elif any(word in user_input for word in ['admission', 'apply', 'admit']):
            return "For admissions, you need to submit an application form with required documents. Would you like details about the admission process?"
        
        elif any(word in user_input for word in ['fee', 'cost', 'payment']):
            return "The fee structure varies by course. You can find detailed fee information on our college website or contact the administration office."
        
        elif any(word in user_input for word in ['hostel', 'accommodation', 'stay']):
            return "Yes, we have hostel facilities for both boys and girls. Would you like information about hostel fees or amenities?"
        
        elif any(word in user_input for word in ['time', 'timing', 'hour', 'schedule']):
            return "College timings are from 8:00 AM to 5:00 PM, Monday through Saturday."
        
        else:
            return "I'm here to help with college-related inquiries. You can ask me about courses, admissions, fees, hostel facilities, or college timings."

# Create global instance
chatbot = CollegeChatbot()

# Test function
def test_chatbot():
    """Test the chatbot with sample queries"""
    print("Testing chatbot...")
    test_queries = [
        "Hello",
        "What courses do you offer?",
        "How to apply for admission?",
        "What are the college timings?",
        "Do you have hostel facility?",
        "Thank you"
    ]
    
    for query in test_queries:
        response, time_taken = chatbot.get_response(query)
        print(f"Q: {query}")
        print(f"A: {response} ({time_taken:.3f}s)")
        print("-" * 50)

if __name__ == "__main__":
    # Initialize and test
    if chatbot.train():
        print(" Training successful!")
        test_chatbot()
    else:
        print(" Training failed!")