# import streamlit as st
# import pandas as pd
# import numpy as np
# from joblib import load

# # --- Load data & model ---
# df = pd.read_csv("house_prediction.csv")
# model = load("catboost_tuned_model.pkl")  # make sure filename matches

# st.title("🏡 House Price Predictor")

# # --- Sidebar inputs ---
# st.sidebar.header("Enter House Features")
# purpose = st.sidebar.selectbox("Purpose", sorted(df["purpose"].astype(str).unique()))
# property_type = st.sidebar.selectbox("Property Type", sorted(df["property_type"].astype(str).unique()))
# city = st.sidebar.selectbox("City", sorted(df["city"].astype(str).unique()))
# locations = df[df["city"] == city]["location"].astype(str).unique()
# location = st.sidebar.selectbox("Location", sorted(locations))
# bedrooms = st.sidebar.number_input("Bedrooms", min_value=0, max_value=20, value=3)
# baths = st.sidebar.number_input("Baths", min_value=0, max_value=20, value=2)
# area = st.sidebar.number_input("Area (in Marla)", min_value=1.0, max_value=100.0, value=5.0, step=0.1)

# # --- Build a single-row DataFrame aligned to model features ---
# def build_model_row(model, city, location, property_type, purpose, bedrooms, baths, area):
#     row = {
#         "city": str(city),
#         "location": str(location),
#         "property_type": str(property_type),
#         "purpose": str(purpose),
#         "bedrooms": int(bedrooms),
#         "baths": int(baths),
#         "Area_in_Marla": float(area),
#         "total_rooms": int(bedrooms) + int(baths),
#         "city_location": f"{city}_{location}",
#         "price_per_marla": np.nan,  # keep NaN if this existed during training to avoid leakage
#     }
#     try:
#         model_feats = list(model.feature_names_)
#     except Exception:
#         model_feats = list(row.keys())
#     full = {k: row.get(k, np.nan) for k in model_feats}
#     X = pd.DataFrame([full], columns=model_feats)
#     for c in ["bedrooms", "baths", "Area_in_Marla", "total_rooms", "price_per_marla"]:
#         if c in X.columns:
#             X[c] = pd.to_numeric(X[c], errors="coerce")
#     return X

# # --- Main action ---
# if st.sidebar.button("Predict / Compare"):
#     # 1) Try exact match in CSV
#     area_rounded = round(area, 2)
#     exact = df[
#         (df["purpose"] == purpose) &
#         (df["property_type"] == property_type) &
#         (df["city"] == city) &
#         (df["location"] == location) &
#         (df["bedrooms"] == bedrooms) &
#         (df["baths"] == baths) &
#         (df["Area_in_Marla"].round(2) == area_rounded)
#     ]

#     if not exact.empty:
#         actual = float(exact.iloc[0]["actual_price"])
#         predicted_csv = float(exact.iloc[0]["pred_price"])
#         diff = abs(actual - predicted_csv)

#         st.subheader("✅ Exact Row Found")
#         st.write(f"**Predicted Price:** Rs. {predicted_csv:,.0f}")
#         st.write(f"**Actual Price:** Rs. {actual:,.0f}")
#         st.write(f"**Difference:** Rs. {diff:,.0f}")

#     else:
#         # 2) No exact row → silently use model for a single prediction
#         X_one = build_model_row(model, city, location, property_type, purpose, bedrooms, baths, area)
#         try:
#             pred_log = model.predict(X_one)           # model trained on log(price)
#             predicted = float(np.expm1(pred_log))     # back-transform to price
#         except Exception as e:
#             st.error(f"Prediction failed: {e}")
#             predicted = None

#         st.subheader("Result")
#         if predicted is not None:
#             st.write(f"**Predicted Price:** Rs. {predicted:,.0f}")
#         else:
#             st.write("Could not generate a prediction.")

import os, re
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="House Price — Exact CSV + PPM Fallback", layout="centered")

# ---------- CONFIG ----------
CSV_PATH = "house_prediction.csv"
MAX_BEDS, MAX_BATHS, MAX_AREA = 25, 20, 200
AREA_KEY_DP = 2            # exact match uses area rounded to 2 decimals
AREA_FUZZY = 0.05          # if exact key fails, allow ±0.05 marla for "near-exact"

ALIASES = {
    "purpose": ["purpose","Purpose"],
    "city": ["city","City"],
    "location": ["location","Location","Locality","Area","area_name"],
    "property_type": ["property_type","Property_Type","type","Type","propertyType"],
    "bedrooms": ["bedrooms","Beds","beds","bed"],
    "baths": ["baths","Baths","bath","bathrooms","Bathrooms"],
    "area_marla": ["Area_in_Marla","area_in_marla","Area in Marla","Marla","marla"],
    "pred_price": ["pred_price","Predicted Price","prediction","y_pred"],
    "actual_price": ["actual_price","price","Price","Actual Price"],
    "price_per_marla": ["price_per_marla","Price_per_Marla","price per marla","price_per_Merla","price per Merla"],
}

# ---------- helpers ----------
def find_col(df, key):
    for c in ALIASES.get(key, []):
        if c in df.columns: return c
    return None

def norm_str(x):
    if pd.isna(x): return ""
    s = str(x).strip().lower()
    return re.sub(r"\s+", " ", s)

def to_float(x):
    if pd.isna(x): return np.nan
    if isinstance(x, (int, float, np.number)): return float(x)
    s = str(x).replace(",", "").strip()
    try: return float(s)
    except: return np.nan

# ---------- load ----------
if not os.path.exists(CSV_PATH):
    st.error("CSV not found. Put **house_prediction.csv** next to app.py.")
    st.stop()

df = pd.read_csv(CSV_PATH)

# map columns
cols = {k: find_col(df, k) for k in ALIASES.keys()}
needed = ["purpose","city","property_type","location","bedrooms","baths","area_marla"]
missing = [k for k in needed if not cols[k]]
if missing:
    st.error("Missing required columns in CSV: " + ", ".join(missing))
    st.stop()

# create normalized shadow view (do NOT mutate original df)
dfN = pd.DataFrame(index=df.index)
dfN["purpose_n"]       = df[cols["purpose"]].astype(str).map(norm_str)
dfN["city_n"]          = df[cols["city"]].astype(str).map(norm_str)
dfN["location_n"]      = df[cols["location"]].astype(str).map(norm_str)
dfN["property_type_n"] = df[cols["property_type"]].astype(str).map(norm_str)
dfN["bedrooms_n"]      = pd.to_numeric(df[cols["bedrooms"]], errors="coerce").fillna(-1).astype(int)
dfN["baths_n"]         = pd.to_numeric(df[cols["baths"]], errors="coerce").fillna(-1).astype(int)
dfN["area_n"]          = pd.to_numeric(df[cols["area_marla"]].apply(to_float), errors="coerce")

# exact key (area rounded to 2 d.p.)
def make_key(p, c, l, t, b, ba, a):
    return "|".join([
        norm_str(p), norm_str(c), norm_str(l), norm_str(t),
        str(int(b)), str(int(ba)), f"{float(a):.{AREA_KEY_DP}f}"
    ])

dfN["key"] = [
    make_key(p, c, l, t, b, ba, round(a if pd.notna(a) else np.nan, AREA_KEY_DP))
    for p, c, l, t, b, ba, a in zip(
        dfN["purpose_n"], dfN["city_n"], dfN["location_n"], dfN["property_type_n"],
        dfN["bedrooms_n"], dfN["baths_n"], dfN["area_n"]
    )
]

# ensure price_per_marla exists or computable
ppm_col = cols["price_per_marla"]
if not ppm_col:
    if cols["actual_price"] and cols["area_marla"]:
        # compute on the fly (not writing back)
        ppm_series = pd.to_numeric(df[cols["actual_price"]], errors="coerce") / pd.to_numeric(df[cols["area_marla"]], errors="coerce")
        df = df.copy()
        df["__ppm__"] = ppm_series
        ppm_col = "__ppm__"
    else:
        ppm_col = None

# ---------- SIDEBAR (read-only lists) ----------
st.sidebar.header("Available values (read-only)")
def list_vals(colkey):
    c = cols[colkey]
    return sorted(df[c].astype(str).dropna().unique().tolist()) if c else []

st.sidebar.markdown("**Purposes**")
st.sidebar.write(list_vals("purpose"))
st.sidebar.markdown("**Cities**")
st.sidebar.write(list_vals("city"))
st.sidebar.markdown("**Property Types**")
st.sidebar.write(list_vals("property_type"))

# ---------- MAIN UI ----------
st.title("🏠 House Price — Exact Lookup + PPM Fallback (CSV Only)")

purpose = st.selectbox("Purpose", list_vals("purpose") or ["Unknown"])
city    = st.selectbox("City", sorted(
    df.loc[df[cols["purpose"]].astype(str)==purpose, cols["city"]].astype(str).unique().tolist()
) or list_vals("city"))
ptype   = st.selectbox("Property Type", sorted(
    df.loc[
        (df[cols["purpose"]].astype(str)==purpose) &
        (df[cols["city"]].astype(str)==city),
        cols["property_type"]
    ].astype(str).unique().tolist()
) or list_vals("property_type"))
location = st.selectbox("Location", sorted(
    df.loc[
        (df[cols["purpose"]].astype(str)==purpose) &
        (df[cols["city"]].astype(str)==city) &
        (df[cols["property_type"]].astype(str)==ptype),
        cols["location"]
    ].astype(str).unique().tolist()
) or list_vals("location"))

c1, c2, c3 = st.columns(3)
with c1: bedrooms = st.number_input("Bedrooms", 0, MAX_BEDS, 0, 1)
with c2: baths    = st.number_input("Baths",     0, MAX_BATHS, 0, 1)
with c3: area     = st.number_input("Area (Marla)", 0.00, float(MAX_AREA), 0.00, 0.10, format="%.2f")  # decimals OK

st.divider()

# ---------- matching & prediction ----------
def exact_block():
    """Exact match using normalized strings + ints + area rounded to 2 d.p."""
    key = make_key(purpose, city, location, ptype, bedrooms, baths, round(area, AREA_KEY_DP))
    return df.loc[dfN["key"] == key]

def fuzzy_block():
    """If exact fails, keep same attrs but allow ±AREA_FUZZY marla."""
    m = (
        (dfN["purpose_n"] == norm_str(purpose)) &
        (dfN["city_n"] == norm_str(city)) &
        (dfN["location_n"] == norm_str(location)) &
        (dfN["property_type_n"] == norm_str(ptype)) &
        (dfN["bedrooms_n"] == int(bedrooms)) &
        (dfN["baths_n"] == int(baths))
    )
    m &= np.abs(dfN["area_n"] - float(area)) <= AREA_FUZZY
    return df.loc[m]

def pick_price(block: pd.DataFrame):
    """Prefer pred_price; else actual_price. Median across ties."""
    if block.empty: return None, None
    if cols["pred_price"] and cols["pred_price"] in block.columns:
        s = pd.to_numeric(block[cols["pred_price"]], errors="coerce").dropna()
        if not s.empty: return float(s.median()), "CSV pred_price"
    if cols["actual_price"] and cols["actual_price"] in block.columns:
        s2 = pd.to_numeric(block[cols["actual_price"]], errors="coerce").dropna()
        if not s2.empty: return float(s2.median()), "CSV actual_price"
    return None, None

def ppm_predict():
    """Median price_per_marla on same (purpose, city, property_type, location) × area."""
    if not ppm_col: return None
    q = (
        (dfN["purpose_n"] == norm_str(purpose)) &
        (dfN["city_n"] == norm_str(city)) &
        (dfN["location_n"] == norm_str(location)) &
        (dfN["property_type_n"] == norm_str(ptype))
    )
    base = df.loc[q]
    series = pd.to_numeric(base[ppm_col], errors="coerce").dropna() if (ppm_col in base.columns) else pd.Series([], dtype=float)
    if series.empty:
        series = pd.to_numeric(df[ppm_col], errors="coerce").dropna() if ppm_col in df.columns else pd.Series([], dtype=float)
    if series.empty: return None
    ppm_med = float(series.median())
    return ppm_med * float(area)

def similar_rows(k=2):
    """Return 1-2 most similar rows within same purpose/city/type/location, nearest by bedrooms/baths/area."""
    q = (
        (dfN["purpose_n"] == norm_str(purpose)) &
        (dfN["city_n"] == norm_str(city)) &
        (dfN["location_n"] == norm_str(location)) &
        (dfN["property_type_n"] == norm_str(ptype))
    )
    cand = df.loc[q].copy()
    if cand.empty: return cand

    # distance = |beds-beds0| + |baths-baths0| + |area-area0| (normalize area by 5 marla)
    b = pd.to_numeric(cand[cols["bedrooms"]], errors="coerce").fillna(0)
    ba = pd.to_numeric(cand[cols["baths"]], errors="coerce").fillna(0)
    a = pd.to_numeric(cand[cols["area_marla"]].apply(to_float), errors="coerce").fillna(0.0)
    dist = (b.sub(bedrooms).abs() + ba.sub(baths).abs() + (a.sub(float(area)).abs() / 5.0))
    cand = cand.assign(__dist__=dist)
    cand = cand.sort_values("__dist__").drop(columns="__dist__")
    return cand.head(k)

# ---------- action ----------
if st.button("Get Price", use_container_width=True):
    block = exact_block()
    price, src_used = pick_price(block)

    if price is None:
        block2 = fuzzy_block()
        price, src_used = pick_price(block2)
        if price is None:
            price = ppm_predict()
            src_used = "price_per_marla" if price is not None else None
            block = block2  # show near-exact if any
        else:
            block = block2

    if price is None:
        st.error("No exact/near-exact row found, and price_per_marla not usable.")
    else:
        st.subheader("Estimated Price")
        st.metric("Price", f"{price:,.0f}")
        st.caption(f"Source: {src_used}")

        # show up to 2 similar rows
        sims = similar_rows(k=2)
        if not sims.empty:
            st.markdown("**Similar rows (1–2):**")
            show_cols = [c for c in [
                cols["purpose"], cols["city"], cols["location"], cols["property_type"],
                cols["bedrooms"], cols["baths"], cols["area_marla"],
                cols["pred_price"], cols["actual_price"], cols["price_per_marla"]
            ] if c in sims.columns]
            st.dataframe(sims[show_cols])
        else:
            st.caption("No similar rows found.")
