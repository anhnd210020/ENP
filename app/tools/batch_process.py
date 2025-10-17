import json
from datetime import datetime
from app.utils.preprocessor import clean_text
from app.nlp import summarizer_gemini
import pandas as pd

# Read input JSON
input_path = '/home/ducanhhh/email_nlp_project/data/Input_batch_process.json'
with open(input_path, 'r') as f:
    data = json.load(f)

# Assume data is a list of dicts with 'text' and 'images' (list of dicts)
results = []
for entry in data:
    text = clean_text(entry['text'])
    images = entry.get('images', [])
    gem = summarizer_gemini.summarize_and_intent(text, images)
    result = {
        'ts': datetime.utcnow().isoformat() + "Z",
        'text': entry['text'],
        'summary': gem.get('summary', ''),
        'intents': ', '.join(gem.get('intents', ['other'])),
        'images_received': gem.get('images_received', False),
        'content_image': gem.get('content_image', 'No images or image does not match summary')
    }
    results.append(result)

# Create DataFrame
df = pd.DataFrame(results)

# Save to CSV
output_path = '/home/ducanhhh/email_nlp_project/artifacts/Output_batch_process.csv'
df.to_csv(output_path, index=False)