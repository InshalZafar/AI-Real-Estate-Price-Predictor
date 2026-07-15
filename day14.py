from pptx import Presentation

# Create new presentation
prs = Presentation()

def add_bullet_slide(title, content):
    layout = prs.slide_layouts[1]  # Title + Content
    slide = prs.slides.add_slide(layout)
    slide.shapes.title.text = title
    text_frame = slide.placeholders[1].text_frame
    text_frame.clear()
    for line in content.strip().split("\n"):
        p = text_frame.add_paragraph()
        p.text = line.strip()
        if line.startswith("•") or line.startswith("–") or line.startswith("—"):
            p.level = 1
        elif line.startswith("   "):
            p.level = 2
    return slide

# Slide 1 - Title
layout = prs.slide_layouts[0]
slide = prs.slides.add_slide(layout)
slide.shapes.title.text = "House Price Prediction Using Machine Learning"
slide.placeholders[1].text = "EDA → Visualization → CatBoost Model → Streamlit Apps\nPakistan Housing Dataset"

# Slide 2
add_bullet_slide("Problem Statement",
"""
• Real-estate prices vary widely in Pakistan
• Buyers/sellers rely on guesswork or agents
• No standardized tool for quick price estimation
• Need: ML system to predict house prices
""")

# Slide 3
add_bullet_slide("Project Objectives",
"""
• Build ML pipeline for price prediction
• Analyze dataset with EDA & visualization
• Train & compare ML models
• Deploy apps for user-friendly predictions
""")

# Slide 4
add_bullet_slide("Dataset Overview",
"""
• Pakistani housing dataset
• Features: purpose, city, location, property_type, bedrooms, baths, Area_in_Marla, price
• Thousands of listings across Lahore, Islamabad, Karachi, Faisalabad
• Target: actual_price (Rs)
""")

# Slide 5
add_bullet_slide("Data Cleaning",
"""
• Removed duplicates & missing values
• Standardized categories for city & property type
• Converted numeric fields to correct datatypes
• Ensured consistency across dataset
""")

# Slide 6
add_bullet_slide("Feature Engineering",
"""
• Created new features:
   – total_rooms = bedrooms + baths
   – price_per_marla = price / area
• Applied log-transform to price (reduce skewness)
• Prepared categorical features for CatBoost
""")

# Slide 7
add_bullet_slide("Exploratory Data Analysis",
"""
• Distribution of price, area, bedrooms, baths
• City-level comparisons
• Identified outliers (luxury properties)
• Found skewed price distribution
""")

# Slide 8
add_bullet_slide("Visualization Insights",
"""
• Heatmap showed correlation: area, rooms ↔ price
• Scatterplots: price increases with area, but location dominates
• Boxplots: Lahore, Islamabad, Karachi have highest median prices
""")

# Slide 9
add_bullet_slide("Model Training Overview",
"""
• Algorithms tested:
   – XGBoost Regressor
   – RandomForest Regressor
   – CatBoost Regressor
• Training on log(price), predictions back-transformed
""")

# Slide 10
add_bullet_slide("Why CatBoost?",
"""
• Handles categorical features without encoding
• Prevents overfitting with regularization
• Works well with small & large datasets
• Best performance compared to XGBoost & RandomForest
""")

# Slide 11
add_bullet_slide("Model Performance",
"""
• XGBoost → High variance, overfit
• RandomForest → Unstable predictions
• CatBoost → Lowest RMSE, highest R²
• Final Model: CatBoost (saved as catboost_tuned_model.pkl)
""")

# Slide 12
add_bullet_slide("Streamlit App – tried.py",
"""
• Structured input app for predictions
• Workflow:
   1. User selects city, location, property type, area, rooms
   2. Exact match → show actual & predicted price
   3. Near-exact (±0.05 marla) fallback
   4. Else → median price_per_marla prediction
• Shows 1–2 most similar rows
""")

# Slide 13
add_bullet_slide("Streamlit App – local.py",
"""
• NLP-based app for one-line input
• Example: "20 marla house for sale in Lahore DHA, 4 beds 5 baths"
• Workflow:
   – Extract numbers (area, beds, baths)
   – Match purpose, type, city, location
   – Predict: Exact → Near-exact → price_per_marla
• User-friendly like an AI assistant
""")

# Slide 14
add_bullet_slide("End-to-End Workflow",
"""
1. Data Preparation & Cleaning
2. Exploratory Data Analysis
3. Model Training (CatBoost chosen)
4. Deployment:
   – tried.py → structured inputs
   – local.py → NLP one-line input
""")

# Slide 15
add_bullet_slide("Conclusion & Future Work",
"""
• Built ML system for Pakistani house price prediction
• CatBoost gave best results
• Deployed with two Streamlit apps
• Future:
   – Add more cities & features (schools, amenities)
   – Integrate with live real-estate APIs
   – Improve NLP for better text parsing
""")

# Save Presentation
prs.save("house_price_prediction.pptx")
print("✅ 15-slide presentation saved as house_price_prediction.pptx")
