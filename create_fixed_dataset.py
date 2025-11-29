
# create_fixed_dataset.py
import json

def fix_dataset():
    try:
        # Load your current dataset
        print("Loading dataset.json...")
        with open('dataset.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print("Dataset loaded successfully!")
        print(f"Found {len(data['intents'])} intents")
        
        # Fix the field names to match ChatterBot's expected format
        fixed_intents = []
        
        for intent in data['intents']:
            # Create a new intent with corrected field names
            fixed_intent = {}
            
            # Copy the tag
            if 'intent' in intent:
                fixed_intent['tag'] = intent['intent']
            else:
                fixed_intent['tag'] = intent.get('tag', 'unknown')
            
            # Fix patterns field (your dataset uses 'text' but ChatterBot expects 'patterns')
            if 'text' in intent:
                fixed_intent['patterns'] = intent['text']
                print(f"Converted 'text' to 'patterns' for intent: {fixed_intent['tag']}")
            elif 'patterns' in intent:
                fixed_intent['patterns'] = intent['patterns']
            else:
                fixed_intent['patterns'] = []
                print(f"Warning: No patterns found for intent: {fixed_intent['tag']}")
            
            # Copy responses
            if 'responses' in intent:
                fixed_intent['responses'] = intent['responses']
            else:
                fixed_intent['responses'] = ["I don't have a response for that."]
                print(f"Warning: No responses found for intent: {fixed_intent['tag']}")
            
            # Remove unnecessary fields that might confuse ChatterBot
            unnecessary_fields = ['extension', 'context', 'entityType', 'entities']
            for field in unnecessary_fields:
                if field in fixed_intent:
                    del fixed_intent[field]
            
            fixed_intents.append(fixed_intent)
        
        # Create the fixed data structure
        fixed_data = {'intents': fixed_intents}
        
        # Save the fixed dataset
        with open('intents.json', 'w', encoding='utf-8') as f:
            json.dump(fixed_data, f, indent=2, ensure_ascii=False)
        
        print("Fixed dataset saved as intents.json")
        print(f"Processed {len(fixed_intents)} intents successfully!")
        
        # Show a sample of the fixed data
        print("\nSample of fixed data:")
        sample_intent = fixed_intents[0] if fixed_intents else {}
        print(json.dumps(sample_intent, indent=2, ensure_ascii=False))
        
    except FileNotFoundError:
        print("Error: dataset.json file not found. Please make sure it exists in the same directory.")
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format in dataset.json: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

if __name__ == "__main__":
    fix_dataset()