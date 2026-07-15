from pptx import Presentation

def create_big_ppt(output_path="HousePrice_Prediction_Interactive.pptx"):
    prs = Presentation()

    def add_slide(title_text, content_lines=None):
        slide_layout = prs.slide_layouts[1]  # Title + Content
        slide = prs.slides.add_slide(slide_layout)
        title = slide.shapes.title
        content = slide.placeholders[1]
        title.text = title_text
        if content_lines:
            content.text = "\n".join(content_lines)
        else:
            content.text = ""

    # ---------------- Section 1: Intro ----------------
    add_slide("House Price Prediction Project", [
        "End-to-end ML workflow on large dataset (~100,000 rows)",
        "Datasets: Denmark & Pakistan",
        "Models: RandomForest, XGBoost, CatBoost",
        "Tools: Streamlit, LangGraph, Tableau, NLP"
    ])
    add_slide("Project Overview", [
        "✔ Predict housing prices using ML",
        "✔ Compare performance across datasets",
        "✔ Identify best model (CatBoost)",
        "✔ Deploy interactive tools for usability"
    ])
    add_slide("Workflow Diagram", [
        "📂 Dataset (~100k rows) → 🔄 Preprocessing → ⚙️ Model Training",
        "→ 📊 Evaluation → 🖥 Streamlit GUI → 📈 Tableau → 💬 NLP + LangGraph"
    ])
    add_slide("Dataset Importance", [
        "• Large dataset (~100k rows) = realistic challenges",
        "• Denmark dataset: cleaner & structured",
        "• Pakistan dataset: noisier with categorical values"
    ])
    add_slide("Denmark Dataset Overview", [
        "• Clean, structured dataset (~100,000 rows)",
        "• Models performed well consistently",
        "• Served as baseline for comparison"
    ])
    add_slide("Pakistan Dataset Overview", [
        "• Complex dataset (~100,000 rows)",
        "• Contained categorical + missing values",
        "• RF/XGBoost struggled, CatBoost excelled"
    ])

    # ---------------- Section 2: Libraries ----------------
    add_slide("Libraries Used", [
        "• Pandas → handle large CSVs efficiently",
        "• NumPy → numeric arrays & computation",
        "• Scikit-learn → preprocessing, metrics, ML models",
        "• RandomForest / XGBoost / CatBoost → regression models",
        "• Matplotlib/Seaborn → plotting & insights",
        "• Streamlit → GUI",
        "• Tableau → dashboards",
        "• LangChain & LangGraph → NLP + workflow"
    ])
    add_slide("Why These Libraries?", [
        "✔ Pandas/NumPy → scalable data handling",
        "✔ Scikit-learn → standard ML tools",
        "✔ RandomForest → baseline ensemble model",
        "✔ XGBoost → optimized boosting",
        "✔ CatBoost → categorical + large dataset support",
        "✔ Streamlit/Tableau → deployment & visualization",
        "✔ LangChain/LangGraph → interactive Q&A"
    ])
    add_slide("Library Functionality in Project", [
        "📊 Data Handling → Pandas, NumPy",
        "⚙️ ML Models → Scikit-learn, XGBoost, CatBoost",
        "📉 Evaluation → sklearn.metrics",
        "🖥 Deployment → Streamlit",
        "📈 Visualization → Tableau, Matplotlib",
        "💬 NLP Workflow → LangChain, LangGraph"
    ])

    # ---------------- Section 3: Denmark ----------------
    add_slide("Denmark Dataset - Preprocessing", [
        "• Fewer missing values",
        "• Encoding + scaling applied",
        "• Train-test split on 100k rows"
    ])
    add_slide("Denmark Dataset - Model Training", [
        "• Models: RandomForest, XGBoost, CatBoost",
        "• Training smooth with stable results"
    ])
    add_slide("Denmark Dataset - Code Snippet", [
        "from sklearn.ensemble import RandomForestRegressor",
        "model = RandomForestRegressor()",
        "model.fit(X_train, y_train)",
        "preds = model.predict(X_test)"
    ])
    add_slide("Denmark Dataset - Evaluation Table", [
        "Model | R² | MAE | RMSE",
        "RandomForest | ~0.89 | low | low",
        "XGBoost | ~0.90 | low | low",
        "CatBoost | ~0.91 | lowest | lowest"
    ])
    add_slide("Denmark Dataset - Results Visualization", [
        "[Placeholder: Insert feature importance / predicted vs actual chart]"
    ])
    add_slide("Denmark Dataset - Insights", [
        "✔ All models worked well",
        "✔ Stable predictions at scale",
        "✔ CatBoost slightly best"
    ])
    add_slide("Denmark - Key Takeaways", [
        "• Dataset quality simplifies ML tasks",
        "• Even RandomForest performed well",
        "• Good benchmark dataset"
    ])

    # ---------------- Section 4: Pakistan ----------------
    add_slide("Pakistan Dataset - Preprocessing", [
        "• ~100,000 rows with categorical + noisy data",
        "• Encoding & missing value handling critical",
        "• Scaling more complex"
    ])
    add_slide("Pakistan - RandomForest Issues", [
        "❌ Predictions inaccurate",
        "❌ Struggled with categorical encoding",
        "❌ Poor generalization"
    ])
    add_slide("Pakistan - XGBoost Issues", [
        "❌ Failed to capture non-linear patterns",
        "❌ Underfitted on large dataset",
        "❌ Accuracy not acceptable"
    ])
    add_slide("Pakistan - CatBoost Superiority", [
        "✔ Handles categorical data directly",
        "✔ Better accuracy than RF/XGB",
        "✔ Efficient training on 100k+ rows"
    ])
    add_slide("Pakistan Dataset - Code Snippet", [
        "from catboost import CatBoostRegressor",
        "model = CatBoostRegressor(verbose=0)",
        "model.fit(X_train, y_train)",
        "preds = model.predict(X_test)"
    ])
    add_slide("Pakistan Dataset - Evaluation Table", [
        "Model | R² | MAE | RMSE",
        "RandomForest | ~0.70 | high | high",
        "XGBoost | ~0.75 | high | high",
        "CatBoost | ~0.88 | much lower | lower"
    ])
    add_slide("Pakistan - Predictions vs Actual", [
        "[Placeholder: Insert plot comparing actual vs predicted values]"
    ])
    add_slide("Pakistan - Key Takeaways", [
        "✔ CatBoost clearly superior",
        "✔ Dataset complexity = model choice critical",
        "✔ 100k rows tested robustness"
    ])

    # ---------------- Section 5: Comparison ----------------
    add_slide("Denmark vs Pakistan", [
        "Denmark: Clean dataset → stable models",
        "Pakistan: Complex dataset → only CatBoost excelled"
    ])
    add_slide("Which Model Wins?", [
        "🏆 CatBoost Regressor",
        "• Best accuracy on both datasets",
        "• Handles categorical features efficiently",
        "• Scales to 100k rows easily"
    ])
    add_slide("Dataset Quality vs Model Choice", [
        "• Clean data → most models succeed",
        "• Noisy data → advanced models required",
        "• CatBoost = strong choice for large, messy datasets"
    ])

    # ---------------- Section 6: Tools ----------------
    add_slide("Streamlit GUI Overview", [
        "• Upload CSV → Predict house prices",
        "• Works with 100k+ rows",
        "• User-friendly app"
    ])
    add_slide("Streamlit - Code Snippet", [
        "import streamlit as st",
        "uploaded = st.file_uploader('Upload CSV')",
        "if uploaded:",
        "   data = pd.read_csv(uploaded)",
        "   st.write(model.predict(data))"
    ])
    add_slide("NLP Extension - LangChain", [
        "• Natural language queries",
        "• Converts text → structured queries",
        "• User asks: 'Predict price of 5 marla house'"
    ])
    add_slide("LangGraph Workflow", [
        "• Automates multi-step ML workflows",
        "• Manages chatbot memory/state",
        "• Enhances interactivity"
    ])
    add_slide("Tableau Visualization", [
        "• Dashboards for 100k+ predictions",
        "• Feature importance visualization",
        "• Actual vs Predicted trends"
    ])
    add_slide("Tableau - Dashboard Insights", [
        "[Placeholder: Screenshot of Tableau dashboard with KPIs/graphs]"
    ])
    add_slide("Interactive Q&A Slide", [
        "Q: Why did CatBoost win?",
        "A: Handles categorical + large dataset efficiently"
    ])
    add_slide("Why Tools Matter", [
        "✔ Streamlit → makes ML usable",
        "✔ Tableau → powerful visual analytics",
        "✔ NLP + LangGraph → interactivity",
        "✔ End-to-end pipeline achieved"
    ])

    # ---------------- Section 7: Wrap-up ----------------
    add_slide("Key Learnings", [
        "✔ Dataset quality impacts model accuracy",
        "✔ CatBoost excels on categorical + large data",
        "✔ Evaluation crucial to compare models",
        "✔ Deployment & visualization add value"
    ])
    add_slide("Workflow Recap Diagram", [
        "📂 Dataset → Preprocessing → ML Models → Evaluation",
        "→ Streamlit → Tableau → NLP/LangGraph → Insights"
    ])
    add_slide("Future Improvements", [
        "• Try Deep Learning (ANNs)",
        "• Deploy models on cloud (AWS/GCP)",
        "• Real-time prediction APIs",
        "• Expand datasets globally"
    ])
    add_slide("Conclusion", [
        "• Large dataset (~100k rows) successfully handled",
        "• Denmark → stable results",
        "• Pakistan → CatBoost best",
        "• Extended with Streamlit, NLP, Tableau, LangGraph"
    ])
    add_slide("Final Summary", [
        "🏆 CatBoost is best for this project",
        "✔ Robust predictions on large dataset",
        "✔ Deployment & visualization completed",
        "✔ Valuable end-to-end learning outcome"
    ])

    # ---------------- Section 8: Placeholders ----------------
    add_slide("Screenshot Placeholder - GUI", [])
    add_slide("Screenshot Placeholder - Tableau", [])
    add_slide("Screenshot Placeholder - Predictions", [])

    prs.save(output_path)
    print(f"✅ Big Interactive PPT saved as: {output_path}")


if __name__ == "__main__":
    create_big_ppt()
