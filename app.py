from flask import Flask, render_template, request, jsonify
from scraper import scrape_reviews  # Function to scrape reviews from a given URL
from model import load_models, classify_reviews  # Functions to load models and classify reviews
from preprocessing import preprocess_text  # Function for text preprocessing
import pandas as pd
import os
import google.generativeai as genai

# Initialize Flask app
app = Flask(__name__)

# Configure Gemini API
genai.configure(api_key="AIzaSyDyRudodC_GIvDHxZnEFg0ra5rs8f5oqi0")

# Load the pre-trained Word2Vec and SVM models
word2vec_model, svm_model = load_models()

def generate_product_summary(reviews_text):
    """
    Generate product pros, cons, and purchase recommendation using Gemini API based on reviews.
    
    Args:
        reviews_text: List of review texts
    
    Returns:
        Dictionary with 'pros', 'cons', and 'recommendation' 
    """
    try:
        print("Starting Gemini API call...")
        
        # Combine reviews for analysis
        combined_reviews = "\n".join([f"- {review[:200]}" for review in reviews_text[:30]])  # Limit to 30 reviews, 200 chars each
        
        print(f"Processing {len(reviews_text[:30])} reviews")
        
        # Create prompt for Gemini
        prompt = f"""Analyze the following product reviews and provide a comprehensive summary.

Reviews:
{combined_reviews}

Please provide:
1. Top 5 PROS (positive aspects) - be specific and concise
2. Top 5 CONS (negative aspects) - be specific and concise  
3. RECOMMENDATION: Based on the reviews, is this product worth purchasing? Provide a clear verdict (Worth Buying/Not Recommended/Consider Alternatives) with a brief 2-3 sentence explanation.

Format your response EXACTLY as:
PROS:
- [pro 1]
- [pro 2]
- [pro 3]
- [pro 4]
- [pro 5]

CONS:
- [con 1]
- [con 2]
- [con 3]
- [con 4]
- [con 5]

RECOMMENDATION:
[Your verdict and explanation]"""
        
        # Generate content using Gemini
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(prompt)
        
        print("Gemini API response received")
        print(f"Response text: {response.text[:500]}")
        
        # Parse the response
        response_text = response.text
        pros = []
        cons = []
        recommendation = ""
        
        lines = response_text.split('\n')
        current_section = None
        
        for line in lines:
            line = line.strip()
            if 'PROS:' in line.upper() or 'PROS' in line.upper():
                current_section = 'pros'
            elif 'CONS:' in line.upper() or 'CONS' in line.upper():
                current_section = 'cons'
            elif 'RECOMMENDATION:' in line.upper() or 'RECOMMENDATION' in line.upper():
                current_section = 'recommendation'
            elif line.startswith('-') or line.startswith('•') or line.startswith('*'):
                cleaned_line = line.lstrip('-•*').strip()
                if cleaned_line and current_section == 'pros':
                    pros.append(cleaned_line)
                elif cleaned_line and current_section == 'cons':
                    cons.append(cleaned_line)
            elif line and current_section == 'recommendation':
                recommendation += line + " "
        
        print(f"Parsed {len(pros)} pros, {len(cons)} cons")
        
        return {
            "pros": pros[:5] if pros else ["Highly rated by customers", "Good quality based on reviews"], 
            "cons": cons[:5] if cons else ["Some mixed feedback noted"],
            "recommendation": recommendation.strip() or "Based on the reviews, this product has mostly positive feedback and could be worth considering."
        }
    
    except Exception as e:
        print(f"ERROR in generate_product_summary: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "pros": ["API Error - Please check Gemini API key or connection"], 
            "cons": ["Could not analyze reviews"],
            "recommendation": f"Error: {str(e)}"
        }

@app.route('/')
def index():
    """
    Render the home page (index.html).
    """
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    """
    API endpoint to analyze reviews from a given product URL.
    - Scrapes reviews using `scrape_reviews()`.
    - Preprocesses reviews using `preprocess_text()`.
    - Classifies reviews using the trained SVM model.
    - Returns the analysis results as JSON.
    """
    data = request.json
    url = data.get('url')  # Extract the URL from the request
    
    if not url:
        return jsonify({"error": "No URL provided"}), 400  # Return error if URL is missing
    
    reviews = scrape_reviews(url)  # Scrape reviews from the given URL
    if reviews.empty:
        return jsonify({"error": "No reviews found"}), 404  # Return error if no reviews found
    
    if "Review Text" not in reviews.columns or "Rating" not in reviews.columns:
        return jsonify({"error": "Invalid reviews format"}), 400  # Return error if data format is incorrect
    
    # Preprocessing reviews before classification
    preprocessed_reviews = []
    for i, review in enumerate(reviews["Review Text"]):
        review_text = preprocess_text(review)  # Clean and preprocess review text
        rating = reviews.iloc[i]["Rating"]  # Extract rating
        preprocessed_reviews.append({"Review Text": review_text, "Rating": rating})
    
    # Predict whether reviews are real or fake
    predictions = classify_reviews(preprocessed_reviews, word2vec_model, svm_model)
    
    # Create a DataFrame to store results
    df = pd.DataFrame({
        "Review": reviews["Review Text"],
        "Rating": reviews["Rating"],
        "Prediction": predictions
    })
    
    # Map predictions to human-readable labels
    df["Prediction"] = df["Prediction"].map({1: "Fake (Computer Generated)", 0: "Real (Original)"})
    
    # Generate product summary using Gemini API
    product_summary = generate_product_summary(reviews["Review Text"].tolist())
    
    # Convert DataFrame to dictionary format for JSON response
    result = {
        "reviews": df.to_dict(orient='records'),
        "summary": product_summary
    }
    return jsonify(result)

if __name__ == '__main__':
    """
    Run the Flask application on the assigned port.
    Uses an environment variable for port if available (for deployment),
    otherwise defaults to port 5000.
    """
    port = int(os.environ.get("PORT", 5000))  # Get the assigned port for deployment
    app.run(host='0.0.0.0', port=port, debug=True)  # Run the Flask app
