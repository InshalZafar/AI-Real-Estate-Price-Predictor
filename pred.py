import streamlit as st
import pandas as pd
import numpy as np

# Load predictions CSV
df = pd.read_csv("house_prediction.csv")

# Title
st.title("🏡 House Price Predictor: Compare Actual vs Predicted (CSV Only)")

# Sidebar inputs
st.sidebar.header("Enter House Features")
purpose = st.sidebar.selectbox("Purpose", sorted(df["purpose"].unique()))
property_type = st.sidebar.selectbox("Property Type", sorted(df["property_type"].unique()))
city = st.sidebar.selectbox("City", sorted(df["city"].unique()))
locations = df[df["city"] == city]["location"].unique()
location = st.sidebar.selectbox("Location", sorted(locations))
bedrooms = st.sidebar.number_input("Bedrooms", min_value=0, max_value=20, value=3)
baths = st.sidebar.number_input("Baths", min_value=0, max_value=20, value=2)
area = st.sidebar.number_input("Area (in Marla)", min_value=1.0, max_value=100.0, value=5.0, step=0.1)

# On button click, extract from CSV
if st.sidebar.button("Show Data from CSV"):
    # Match exact row (float-safe for area)
    area_rounded = round(area, 2)
    match = df[
        (df["purpose"] == purpose) &
        (df["property_type"] == property_type) &
        (df["city"] == city) &
        (df["location"] == location) &
        (df["bedrooms"] == bedrooms) &
        (df["baths"] == baths) &
        (df["Area_in_Marla"].round(2) == area_rounded)
    ]

    if not match.empty:
        actual = match.iloc[0]["actual_price"]
        predicted = match.iloc[0]["pred_price"]
        difference = abs(actual - predicted)

        st.subheader("🔍 Prediction Result (From CSV)")
        st.write(f"**Predicted Price:** Rs. {predicted:,.0f}")
        st.write(f"**Actual Price:** Rs. {actual:,.0f}")
        st.write(f"**Difference (Actual - Predicted):** Rs. {difference:,.0f}")

        # Top 5 closest matches by prediction difference
        df["price_diff"] = abs(df["pred_price"] - predicted)
        top_matches = df.nsmallest(5, "price_diff")

        st.markdown("### 🔎 Top 5 Closest Matches")
        st.dataframe(top_matches[[
            "property_type", "city", "location", "bedrooms", "baths", "Area_in_Marla",
            "actual_price", "pred_price", "price_diff"
        ]].rename(columns={
            "pred_price": "Predicted",
            "actual_price": "Actual",
            "price_diff": "Difference"
        }))
    else:
        st.warning("⚠️ Exact match not found in dataset.")


# import re
# from difflib import get_close_matches
# from pathlib import Path
# import streamlit as st
# import pandas as pd
# import numpy as np

# # -----------------------------
# # App UI
# # -----------------------------
# st.set_page_config(page_title="House Price NL", layout="centered")
# st.title("House Price — One-Line Free Text")

# st.markdown("**Example:** `need 5 marla penthouse 3 bed 3 bath for sale in Lahore Askari 11`")

# # -----------------------------
# # Load CSV
# # -----------------------------
# CSV_PATHS = ["house_prediction.csv"]
# df = None
# for p in CSV_PATHS:
#     if Path(p).exists():
#         df = pd.read_csv(p)
#         break
# if df is None:
#     st.error("Trained data not found. Place 'house_prediction.csv' next to this script.")
#     st.stop()

# # Normalize column names for actual/pred
# cols = {c.lower(): c for c in df.columns}
# ACTUAL_COL = cols.get("actual_price", cols.get("actual"))
# PRED_COL   = cols.get("pred_price", cols.get("predicted_price", cols.get("predicted")))
# if ACTUAL_COL is None or PRED_COL is None:
#     st.error("Data must contain columns for actual and predicted price (e.g., 'actual_price' & 'pred_price').")
#     st.stop()

# # Ensure required columns exist
# need_cols = ["city", "location", "property_type", "purpose", "bedrooms", "baths", "Area_in_Marla"]
# missing_cols = [c for c in need_cols if c not in df.columns]
# if missing_cols:
#     st.error(f"Missing columns in CSV: {', '.join(missing_cols)}")
#     st.stop()

# # -----------------------------
# # Cleanup & canonicalization
# # -----------------------------
# # numerics
# df["bedrooms"] = pd.to_numeric(df["bedrooms"], errors="coerce").fillna(0).astype(int)
# df["baths"] = pd.to_numeric(df["baths"], errors="coerce").fillna(0).astype(int)
# df["Area_in_Marla"] = pd.to_numeric(df["Area_in_Marla"], errors="coerce")

# # text → casefold/strip
# for col in ["city", "location", "property_type", "purpose"]:
#     df[col] = df[col].astype(str).str.strip().str.casefold()

# # canonicalize purpose
# PURPOSE_CANON = {
#     "for sale": "sale", "sale": "sale", "sell": "sale",
#     "for rent": "rent", "rent": "rent", "rental": "rent"
# }
# df["purpose"] = df["purpose"].map(lambda x: PURPOSE_CANON.get(x, x))

# # vocabularies
# ALL_CITIES = sorted(df["city"].dropna().unique().tolist())
# ALL_LOCS = sorted(df["location"].dropna().unique().tolist())
# ALL_TYPES = sorted(df["property_type"].dropna().unique().tolist())

# # fast lookup with space-insensitive keys too
# def _stripsp(s): return re.sub(r"\s+", "", s or "")
# CITY_KEYS = {c: (_stripsp(c)) for c in ALL_CITIES}
# LOC_KEYS  = {l: (_stripsp(l)) for l in ALL_LOCS}
# TYPE_KEYS = {t: (_stripsp(t)) for t in ALL_TYPES}

# # synonyms for property types (add as needed)
# TYPE_SYNONYMS = {
#     "penthouse": ["pent house", "pent-house"],
#     "house": ["home"],
#     "flat": ["apartment", "apt"],
# }

# # -----------------------------
# # Extraction helpers
# # -----------------------------
# def best_match(q: str, candidates: list[str], key_map: dict[str, str], extra_aliases: dict[str, list[str]]|None=None):
#     """
#     Match by:
#     1) exact substring
#     2) space-insensitive substring
#     3) fuzzy (difflib)
#     4) alias list
#     Returns matched canonical string or None.
#     """
#     if not q or not candidates:
#         return None
#     q_low = q.casefold()
#     q_nos = _stripsp(q_low)

#     # exact substring
#     for c in candidates:
#         if c in q_low:
#             return c

#     # space-insensitive substring
#     for c in candidates:
#         if key_map.get(c, "") in q_nos:
#             return c

#     # aliases
#     if extra_aliases:
#         for canon, alias_list in extra_aliases.items():
#             for alias in alias_list:
#                 alias_low = alias.casefold()
#                 if alias_low in q_low or _stripsp(alias_low) in q_nos:
#                     # find closest actual dataset type to this canon if present
#                     # else return canon if exists in dataset
#                     if canon in candidates:
#                         return canon

#     # fuzzy (use short list to avoid false positives)
#     close = get_close_matches(q_low, candidates, n=1, cutoff=0.85)
#     if close:
#         return close[0]

#     return None

# def extract_free_text(query: str):
#     """Extract area/beds/baths/purpose/city/location/property_type from one free-text line."""
#     q = query.strip().casefold()
#     q_nos = _stripsp(q)

#     # area (marla)
#     # accept: "5 marla", "5.5 marlas", "area 5", "5m"
#     area = None
#     m = re.search(r'(\d+(?:\.\d+)?)\s*(marla|marlas?|m)\b', q)
#     if m:
#         area = float(m.group(1))
#     else:
#         # fallback: last standalone number may be area if tagged as area
#         m2 = re.search(r'\barea\s*[:=\-]?\s*(\d+(?:\.\d+)?)\b', q)
#         if m2:
#             area = float(m2.group(1))

#     # bedrooms
#     beds = None
#     m = re.search(r'(\d+)\s*(bed|beds|bedroom|bedrooms|room|rooms)\b', q)
#     if m: beds = int(m.group(1))

#     # bathrooms
#     baths = None
#     m = re.search(r'(\d+)\s*(bath|baths|bathroom|bathrooms|washroom|washrooms)\b', q)
#     if m: baths = int(m.group(1))

#     # purpose (prefer rent if both)
#     purpose = None
#     if re.search(r'\brent(ed|ing)?\b|\bfor rent\b|\brental\b', q): purpose = "rent"
#     elif re.search(r'\bsale\b|\bsell(s|ing|ed)?\b|\bfor sale\b', q): purpose = "sale"

#     # city / location / type from vocab
#     city = best_match(q, ALL_CITIES, CITY_KEYS)
#     # limit locations to chosen city if possible
#     if city:
#         loc_cands = sorted(df.loc[df["city"] == city, "location"].dropna().unique().tolist())
#         loc_keys  = {l: _stripsp(l) for l in loc_cands}
#         location = best_match(q, loc_cands, loc_keys)
#         type_cands = sorted(df.loc[(df["city"] == city) & ((df["location"] == location) if location else True), "property_type"].dropna().unique().tolist())
#         type_keys  = {t: _stripsp(t) for t in type_cands}
#         property_type = best_match(q, type_cands, type_keys, TYPE_SYNONYMS)
#     else:
#         location = best_match(q, ALL_LOCS, LOC_KEYS)
#         property_type = best_match(q, ALL_TYPES, TYPE_KEYS, TYPE_SYNONYMS)

#     return {
#         "area": area,
#         "beds": beds,
#         "baths": baths,
#         "purpose": purpose,
#         "city": city,
#         "location": location,
#         "property_type": property_type
#     }

# # -----------------------------
# # UI Inputs
# # -----------------------------
# query = st.text_input("Type your request (one line)")
# top_k = st.number_input("Top-K neighbors (if exact not found)", min_value=1, max_value=20, value=5, step=1)

# # -----------------------------
# # Run
# # -----------------------------
# if st.button("Run"):
#     if not query.strip():
#         st.error("Please type a request.")
#         st.stop()

#     parsed = extract_free_text(query)

#     # Validate critical fields
#     missing = [k for k in ["area", "beds", "baths", "city"] if parsed[k] is None]
#     if missing:
#         st.error("Missing: " + ", ".join(missing) + ". Please include area (marla), bedrooms, bathrooms, and a known city.")
#         st.json(parsed)  # show what we extracted to help the user
#         st.stop()

#     area = float(parsed["area"])
#     beds = int(parsed["beds"])
#     baths = int(parsed["baths"])
#     city = parsed["city"]
#     location = parsed["location"]
#     purpose = parsed["purpose"]
#     property_type = parsed["property_type"]

#     # Build filters (canonical)
#     base_mask = (df["city"] == city)
#     if location:
#         base_mask &= (df["location"] == location)
#     if property_type:
#         base_mask &= (df["property_type"] == property_type)
#     if purpose in ("sale", "rent"):
#         base_mask &= (df["purpose"] == purpose)

#     # Exact match (2 dp on area)
#     exact_mask = base_mask & \
#         (df["bedrooms"] == beds) & \
#         (df["baths"] == baths) & \
#         (df["Area_in_Marla"].round(2) == round(area, 2))
#     exact = df[exact_mask]

#     if not exact.empty:
#         r = exact.iloc[0]
#         actual = float(r[ACTUAL_COL])
#         predicted = float(r[PRED_COL])
#         diff = actual - predicted

#         st.subheader("✅ Exact Match (from trained data)")
#         st.write(f"**City / Location / Type / Purpose:** {city.title()} / {r.get('location','').title()} / {r.get('property_type','').title()} / {r.get('purpose','').title()}")
#         st.write(f"**Beds / Baths / Area:** {beds} / {baths} / {area:.2f} marla")
#         st.write(f"**Predicted Price:** Rs. {predicted:,.0f}")
#         st.write(f"**Actual Price:** Rs. {actual:,.0f}")
#         st.write(f"**Difference:** Rs. {diff:,.0f}")
#     else:
#         pool = df[base_mask].copy()
#         if pool.empty:
#             st.error("No candidates for parsed city/location/type/purpose. Try removing type/location words.")
#             st.json(parsed)
#             st.stop()

#         pool["__dist__"] = (
#             (pool["bedrooms"] - beds).abs()
#             + (pool["baths"] - baths).abs()
#             + (pool["Area_in_Marla"] - area).abs() / 2.0
#         )

#         top = pool.nsmallest(int(top_k), "__dist__").copy()

#         # Weighted predicted estimate
#         w = 1.0 / (1.0 + top["__dist__"])
#         if not np.isfinite(w).any() or w.sum() == 0:
#             w = np.ones_like(top["__dist__"])
#         est_pred = float(np.average(top[PRED_COL], weights=w))
#         est_low  = float(np.percentile(top[PRED_COL], 25))
#         est_high = float(np.percentile(top[PRED_COL], 75))

#         st.subheader("⚠️ Exact match not found — estimated price from nearest neighbors")
#         st.write(f"**Estimated Predicted Price:** Rs. {est_pred:,.0f}  _(IQR: Rs. {est_low:,.0f}–{est_high:,.0f})_")

#         show_cols = ["property_type", "purpose", "city", "location", "bedrooms", "baths", "Area_in_Marla", ACTUAL_COL, PRED_COL, "__dist__"]
#         show_cols = [c for c in show_cols if c in top.columns]
#         table = top[show_cols].rename(columns={ACTUAL_COL: "Actual", PRED_COL: "Predicted", "__dist__": "NearestDist"})
#         st.dataframe(
#             table.style.format({
#                 "Area_in_Marla": "{:.2f}",
#                 "Actual": "Rs {:,.0f}",
#                 "Predicted": "Rs {:,.0f}",
#                 "NearestDist": "{:.2f}",
#             }),
#             use_container_width=True
#         )
//local.py