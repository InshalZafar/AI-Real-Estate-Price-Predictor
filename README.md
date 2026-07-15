# 🏠 House-Price-Prediction-AI

<div align="center">

# 🤖 AI-Powered Real Estate Price Prediction System

A Machine Learning based house price prediction system that estimates property prices using advanced regression techniques, feature engineering, and intelligent prediction pipelines.

Built with **Python, Pandas, Scikit-learn, CatBoost, and Streamlit**, this project demonstrates an end-to-end Machine Learning workflow from raw data processing to real-time prediction.

<br>

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Regression-green)
![CatBoost](https://img.shields.io/badge/CatBoost-Regressor-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-Deployment-red?logo=streamlit)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-purple)

</div>

---

# 📌 Overview

The **House Price Prediction AI** project focuses on predicting real estate prices based on property characteristics such as:

* City
* Location
* Property type
* Area
* Bedrooms
* Bathrooms
* Other relevant features

The project follows a complete Machine Learning pipeline:

```
Raw Dataset

      ↓

Data Cleaning

      ↓

Exploratory Data Analysis

      ↓

Feature Engineering

      ↓

Model Training

      ↓

Model Evaluation

      ↓

Best Model Selection

      ↓

Price Prediction Application
```

---

# ✨ Features

## 📊 Data Analysis & Preprocessing

* Handling missing values
* Removing inconsistent data
* Data exploration
* Feature transformation
* Categorical feature handling

## 🧠 Machine Learning Models

Multiple regression models were explored and compared:

* Linear Regression
* Random Forest Regression
* Gradient Boosting
* CatBoost Regression

## 🚀 CatBoost-Based Prediction

The final prediction system uses **CatBoost Regressor** because of its strong performance on structured/tabular datasets.

Advantages:

✅ Handles categorical features efficiently
✅ Reduces preprocessing complexity
✅ Performs well on real-world datasets
✅ Provides robust predictions

---

# 📈 Exploratory Data Analysis (EDA)

The project analyzes relationships between:

* Property location and price
* Property type and price
* Area and price
* Number of rooms and price

Visualization techniques include:

* Distribution plots
* Correlation analysis
* Feature comparison
* Price trend analysis

---

# 🏗️ Machine Learning Workflow

## 1. Data Collection

Real estate dataset containing property information was used for training and evaluation.

## 2. Data Cleaning

Performed:

* Missing value handling
* Duplicate removal
* Data consistency checks

## 3. Feature Engineering

Features were transformed into machine-readable format:

* Encoding categorical variables
* Preparing numerical features
* Selecting important attributes

## 4. Model Training

Different regression models were trained and evaluated.

Evaluation metrics:

* MAE (Mean Absolute Error)
* RMSE (Root Mean Squared Error)
* R² Score

## 5. Model Deployment

A Streamlit application allows users to enter property details and receive predicted prices instantly.

---

# 🖥️ Application Workflow

```
User Input

    ↓

Property Features

    ↓

Preprocessing Pipeline

    ↓

Trained CatBoost Model

    ↓

Predicted House Price

    ↓

Result Display
```

---

# 📂 Project Structure

```
House-Price-Prediction-AI

│
├── data/
│   └── Dataset files
│
├── notebooks/
│   ├── model.ipynb
│   └── pred.ipynb
│
├── models/
│   └── Trained ML models
│
├── src/
│   ├── Data processing
│   ├── Model training
│   └── Prediction scripts
│
├── app.py
│
├── requirements.txt
│
└── README.md
```

---

# 🛠️ Technologies Used

| Technology   | Purpose                    |
| ------------ | -------------------------- |
| Python       | Core development           |
| Pandas       | Data manipulation          |
| NumPy        | Numerical operations       |
| Scikit-learn | ML algorithms & evaluation |
| CatBoost     | Regression model           |
| Matplotlib   | Visualization              |
| Seaborn      | Statistical analysis       |
| Streamlit    | Web application deployment |
| Joblib       | Model serialization        |

---

# 🚀 Installation & Usage

## Clone Repository

```bash
git clone https://github.com/yourusername/House-Price-Prediction-AI.git
```

Navigate:

```bash
cd House-Price-Prediction-AI
```

## Create Virtual Environment

```bash
python -m venv venv
```

Activate:

Windows:

```bash
venv\Scripts\activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Run Application

```bash
streamlit run app.py
```

Open:

```
http://localhost:8501
```

---

# 📊 Results & Insights

The project demonstrates that:

* Proper preprocessing significantly improves prediction quality.
* Feature selection plays an important role in regression problems.
* CatBoost performs effectively on structured real estate datasets.

---

# 🔮 Future Improvements

Possible enhancements:

* Add live property data scraping
* Deploy using Docker
* Add cloud deployment
* Add explainable AI using SHAP
* Add interactive price comparison dashboard
* Improve NLP-based property search

---

# 🎯 Learning Outcomes

Through this project, I explored:

✔ Complete Machine Learning lifecycle
✔ Real-world data preprocessing
✔ Regression model comparison
✔ Feature engineering techniques
✔ Model deployment
✔ Building practical AI applications

---

# 👨‍💻 Author

**Inshal Zafar**

AI / Machine Learning Engineer Enthusiast

---

<div align="center">

⭐ If you find this project useful, consider giving it a star!

</div>
