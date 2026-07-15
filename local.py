

# import re, difflib, os
# import numpy as np
# import pandas as pd
# import streamlit as st

# st.set_page_config(page_title="🏡 House Price Predictor (One-Line)", layout="centered")

# # ======= CONFIG (tuned for your CSV) =======
# CSV_PATH   = "house_prediction.csv"     # uses your exact headers
# AREA_DP    = 2                          # exact match rounds area to 2 d.p.
# AREA_FUZZY = 0.05                       # near-exact window in marla
# SHOW_PARSED = True                      # show parsed fields for quick sanity check

# # ======= LOAD DATA =======
# if not os.path.exists(CSV_PATH):
#     st.error("CSV not found. Put **house_prediction.csv** next to app.py.")
#     st.stop()

# df = pd.read_csv(CSV_PATH)

# # enforce expected headers (from your sample)
# expected = [
#     "property_type","actual_price","location","city","baths","purpose",
#     "bedrooms","Area_in_Marla","price_per_marla","total_rooms","pred_price"
# ]
# missing = [c for c in ["property_type","location","city","baths","purpose","bedrooms","Area_in_Marla"] if c not in df.columns]
# if missing:
#     st.error("Missing required columns in CSV: " + ", ".join(missing))
#     st.stop()

# # quick normalized view (do not mutate df)
# def norm(s): 
#     if pd.isna(s): return ""
#     return re.sub(r"\s+", " ", str(s).strip().lower())

# def nkey(s):
#     """Lowercase + remove non-alnum to match 'F-10' ~ 'f10', 'Phase 6' ~ 'phase6'."""
#     return re.sub(r"[^a-z0-9]+", "", norm(s))

# dfN = pd.DataFrame(index=df.index)
# dfN["ptype"]    = df["property_type"].astype(str).map(norm)
# dfN["city"]     = df["city"].astype(str).map(norm)
# dfN["location"] = df["location"].astype(str).map(norm)
# dfN["purpose"]  = df["purpose"].astype(str).map(norm)
# dfN["beds"]     = pd.to_numeric(df["bedrooms"], errors="coerce").fillna(-1).astype(int)
# dfN["baths"]    = pd.to_numeric(df["baths"], errors="coerce").fillna(-1).astype(int)
# dfN["area"]     = pd.to_numeric(df["Area_in_Marla"], errors="coerce")

# def make_key(purpose, city, location, ptype, beds, baths, area):
#     return "|".join([
#         norm(purpose), norm(city), norm(location), norm(ptype),
#         str(int(beds)), str(int(baths)), f"{float(area):.{AREA_DP}f}"
#     ])

# dfN["key"] = [
#     make_key(p, c, l, t, b, ba, round(a if pd.notna(a) else np.nan, AREA_DP))
#     for p, c, l, t, b, ba, a in zip(
#         dfN["purpose"], dfN["city"], dfN["location"], dfN["ptype"],
#         dfN["beds"], dfN["baths"], dfN["area"]
#     )
# ]

# # catalogs from CSV (so we always return real values)
# CAT_PURPOSE = sorted(df["purpose"].astype(str).dropna().unique().tolist())
# CAT_CITY    = sorted(df["city"].astype(str).dropna().unique().tolist())
# CAT_PTYPE   = sorted(df["property_type"].astype(str).dropna().unique().tolist())
# CAT_LOC     = sorted(df["location"].astype(str).dropna().unique().tolist())

# # ======= NLP HELPERS =======
# # Aliases → canonical (mapped into the CSV catalogs dynamically)
# ALIAS_PURPOSE = {
#     "For Sale": ["sale", "for sale", "sell", "buy", "purchase"],
#     "For Rent": ["rent", "for rent", "rental", "lease", "to let"],
# }
# # Property type: include your set + common typos/variants
# ALIAS_PTYPE = {
#     "Upper Portion": ["upper portion","upper potion","upperportion","upper-portion","upper"],
#     "Lower Portion": ["lower portion","lowerportion","lower-portion","lower"],
#     "Flat": ["flat","apartment","apt"],
#     "Penthouse": ["penthouse","pent house","pent-house"],
#     "House": ["house","villa","home"],
#     "Room": ["room","single room","1 room","one room"]
# }
# # City short codes
# ALIAS_CITY = {
#     "Islamabad": ["islamabad","isb"],
#     "Lahore": ["lahore","lhr"],
#     "Karachi": ["karachi","khi"],
#     "Faisalabad": ["faisalabad","fsd"],
# }

# def alias_to_catalog(alias_map, catalog):
#     """
#     Keep only aliases whose canonical form exists in the CSV catalog.
#     That way we never output a value not present in your data.
#     """
#     allowed = {}
#     cat_set = set(catalog)
#     for canonical, syns in alias_map.items():
#         if canonical in cat_set:
#             allowed[canonical] = syns
#     return allowed

# ALIAS_PURPOSE = alias_to_catalog(ALIAS_PURPOSE, CAT_PURPOSE)
# ALIAS_PTYPE   = alias_to_catalog(ALIAS_PTYPE,   CAT_PTYPE)
# ALIAS_CITY    = alias_to_catalog(ALIAS_CITY,    CAT_CITY)

# def numbers_from_text(txt):
#     beds = baths = area_marla = None
#     # bedrooms
#     m = re.search(r'(\d+(?:\.\d+)?)\s*bed', txt)
#     if m: beds = int(float(m.group(1)))
#     # baths
#     m = re.search(r'(\d+(?:\.\d+)?)\s*(bath|baths|bathroom|bathrooms|washroom|washrooms)\b', txt)
#     if m: baths = int(float(m.group(1)))
#     # area in marla / kanal
#     m = re.search(r'(\d+(?:\.\d+)?)\s*(marla|marlas)\b', txt)
#     if m: area_marla = float(m.group(1))
#     m2 = re.search(r'(\d+(?:\.\d+)?)\s*(kanal|kanals)\b', txt)
#     if m2 and area_marla is None:
#         area_marla = float(m2.group(1)) * 20.0
#     return beds or 0, baths or 0, area_marla or 0.0

# def match_field(user_txt, catalog, alias_map=None):
#     """
#     Order: alias hit → substring hit → fuzzy on normalized key.
#     Always returns a value from catalog or None.
#     """
#     if not catalog: return None
#     t = user_txt.lower()

#     # 1) alias
#     if alias_map:
#         for canonical, syns in alias_map.items():
#             for s in syns:
#                 if s in t:
#                     return canonical

#     # 2) direct substring on normalized text
#     low_map = {norm(v): v for v in catalog}
#     for low, orig in low_map.items():
#         if low and low in t:
#             return orig

#     # 3) fuzzy on normalized keys (handles dashes/spaces)
#     cat_keys = {nkey(v): v for v in catalog}
#     pick = difflib.get_close_matches(nkey(t), list(cat_keys.keys()), n=1, cutoff=0.9)
#     return cat_keys[pick[0]] if pick else None

# # locations: smart matching per city + global fallback
# def build_loc_index():
#     by_city = {}
#     for city in CAT_CITY:
#         sub = df[df["city"].astype(str) == city]
#         keys = {}
#         for loc in sub["location"].astype(str).dropna().unique():
#             k = nkey(loc)
#             keys[k] = loc
#             # minor variants
#             keys[k.replace("phase", "ph")] = loc
#             if k.startswith("f") and k[1:].isdigit():
#                 keys[f"f-{k[1:]}"] = loc
#         by_city[city] = keys
#     # global fallback
#     all_idx = {}
#     for dic in by_city.values():
#         all_idx.update(dic)
#     return by_city, all_idx

# LOC_BY_CITY, LOC_ALL = build_loc_index()

# def match_location(user_txt, city):
#     t = nkey(user_txt)
#     # prefer city-specific
#     if city in LOC_BY_CITY:
#         dic = LOC_BY_CITY[city]
#         # direct contains
#         for k, v in dic.items():
#             if k and k in t:
#                 return v
#         # fuzzy
#         pick = difflib.get_close_matches(t, list(dic.keys()), n=1, cutoff=0.92)
#         if pick: return dic[pick[0]]
#     # global
#     for k, v in LOC_ALL.items():
#         if k and k in t:
#             return v
#     pick = difflib.get_close_matches(t, list(LOC_ALL.keys()), n=1, cutoff=0.94)
#     return LOC_ALL[pick[0]] if pick else None

# # ======= PREDICTION HELPERS =======
# def exact_block(purpose, city, location, ptype, beds, baths, area):
#     key = make_key(purpose, city, location, ptype, beds, baths, round(area, AREA_DP))
#     return df.loc[dfN["key"] == key]

# def near_block(purpose, city, location, ptype, beds, baths, area):
#     m = (
#         (dfN["purpose"] == norm(purpose)) &
#         (dfN["city"] == norm(city)) &
#         (dfN["location"] == norm(location)) &
#         (dfN["ptype"] == norm(ptype)) &
#         (dfN["beds"] == int(beds)) &
#         (dfN["baths"] == int(baths))
#     )
#     m &= np.abs(dfN["area"] - float(area)) <= AREA_FUZZY
#     return df.loc[m]

# def pick_price(block: pd.DataFrame):
#     if block.empty: return None, None
#     # prefer pred_price if present, else actual_price
#     if "pred_price" in block.columns:
#         s = pd.to_numeric(block["pred_price"], errors="coerce").dropna()
#         if not s.empty: return float(s.median()), "CSV pred_price"
#     if "actual_price" in block.columns:
#         s2 = pd.to_numeric(block["actual_price"], errors="coerce").dropna()
#         if not s2.empty: return float(s2.median()), "CSV actual_price"
#     return None, None

# def ppm_predict(purpose, city, location, ptype, area):
#     if "price_per_marla" not in df.columns: return None
#     scopes = [
#         (["purpose","city","location","ptype"], [purpose, city, location, ptype]),
#         (["purpose","city","ptype"],            [purpose, city, ptype]),
#         (["city","ptype"],                      [city, ptype]),
#         (["ptype"],                             [ptype]),
#         ([],                                    []),
#     ]
#     for fields, vals in scopes:
#         mask = pd.Series(True, index=df.index)
#         for f, v in zip(fields, vals):
#             if f == "purpose":  mask &= (dfN["purpose"]  == norm(v))
#             if f == "city":     mask &= (dfN["city"]     == norm(v))
#             if f == "location": mask &= (dfN["location"] == norm(v))
#             if f == "ptype":    mask &= (dfN["ptype"]    == norm(v))
#         s = pd.to_numeric(df.loc[mask, "price_per_marla"], errors="coerce").dropna()
#         if not s.empty:
#             return float(s.median()) * float(area)
#     return None

# # ======= UI =======
# st.title("🏡 House Price Predictor — One Line")

# desc = st.text_input(
#     "Enter property description:",
#     placeholder="e.g. 20 marla upper portion for sale in Islamabad F-10, 3 beds 3 baths"
# )

# if st.button("Predict", use_container_width=True):
#     txt = norm(desc)

#     # parse numbers
#     beds, baths, area = numbers_from_text(txt)

#     # parse purpose / type / city using aliases + CSV catalogs
#     purpose = match_field(txt, CAT_PURPOSE, ALIAS_PURPOSE)
#     ptype   = match_field(txt, CAT_PTYPE,   ALIAS_PTYPE)
#     city    = match_field(txt, CAT_CITY,    ALIAS_CITY)

#     # parse location (depends on city; falls back to global)
#     location = match_location(txt, city) if city else match_location(txt, "")

#     # defaults if any missing
#     purpose  = purpose or (CAT_PURPOSE[0] if CAT_PURPOSE else "")
#     ptype    = ptype   or (CAT_PTYPE[0]   if CAT_PTYPE   else "")
#     city     = city    or (CAT_CITY[0]    if CAT_CITY    else "")
#     location = location or (CAT_LOC[0]    if CAT_LOC     else "")
#     beds     = int(beds or 0)
#     baths    = int(baths or 0)
#     area     = float(area or 0.0)

#     if SHOW_PARSED:
#         with st.expander("Parsed values (click to view)"):
#             st.json({
#                 "Purpose": purpose,
#                 "City": city,
#                 "Location": location,
#                 "Property Type": ptype,
#                 "Bedrooms": beds,
#                 "Baths": baths,
#                 "Area (Marla)": round(area, 2),
#             })

#     # predict: exact → near → ppm
#     blk = exact_block(purpose, city, location, ptype, beds, baths, area)
#     price, src = pick_price(blk)

#     if price is None:
#         blk2 = near_block(purpose, city, location, ptype, beds, baths, area)
#         price, src = pick_price(blk2)
#         if price is None:
#             price = ppm_predict(purpose, city, location, ptype, area)
#             src = "price_per_marla" if price is not None else None

#     if price is None:
#         st.error("No price found. Try correcting city/location/type wording to match the CSV.")
#     else:
#         st.subheader("Estimated Price")
#         st.metric("Price", f"{price:,.0f}")
#         st.caption(f"Source: {src}")


# app.py — One-Line NLP → Price from your CSV (shows Actual & Predicted on match)

import re, difflib, os
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="🏡 House Price Predictor (One-Line)", layout="centered")

# ======= CONFIG (tuned for your CSV) =======
CSV_PATH   = "house_prediction.csv"     # uses your exact headers
AREA_DP    = 2                          # exact match rounds area to 2 d.p.
AREA_FUZZY = 0.05                       # near-exact window in marla
SHOW_PARSED = True                      # show parsed fields for quick sanity check

# ======= LOAD DATA =======
if not os.path.exists(CSV_PATH):
    st.error("CSV not found. Put **house_prediction.csv** next to app.py.")
    st.stop()

df = pd.read_csv(CSV_PATH)

# enforce expected headers (from your sample)
required = ["property_type","location","city","baths","purpose","bedrooms","Area_in_Marla"]
missing = [c for c in required if c not in df.columns]
if missing:
    st.error("Missing required columns in CSV: " + ", ".join(missing))
    st.stop()

# quick normalized view (do not mutate df)
def norm(s): 
    if pd.isna(s): return ""
    return re.sub(r"\s+", " ", str(s).strip().lower())

def nkey(s):
    """Lowercase + remove non-alnum to match 'F-10' ~ 'f10', 'Phase 6' ~ 'phase6'."""
    return re.sub(r"[^a-z0-9]+", "", norm(s))

dfN = pd.DataFrame(index=df.index)
dfN["ptype"]    = df["property_type"].astype(str).map(norm)
dfN["city"]     = df["city"].astype(str).map(norm)
dfN["location"] = df["location"].astype(str).map(norm)
dfN["purpose"]  = df["purpose"].astype(str).map(norm)
dfN["beds"]     = pd.to_numeric(df["bedrooms"], errors="coerce").fillna(-1).astype(int)
dfN["baths"]    = pd.to_numeric(df["baths"], errors="coerce").fillna(-1).astype(int)
dfN["area"]     = pd.to_numeric(df["Area_in_Marla"], errors="coerce")

def make_key(purpose, city, location, ptype, beds, baths, area):
    return "|".join([
        norm(purpose), norm(city), norm(location), norm(ptype),
        str(int(beds)), str(int(baths)), f"{float(area):.{AREA_DP}f}"
    ])

dfN["key"] = [
    make_key(p, c, l, t, b, ba, round(a if pd.notna(a) else np.nan, AREA_DP))
    for p, c, l, t, b, ba, a in zip(
        dfN["purpose"], dfN["city"], dfN["location"], dfN["ptype"],
        dfN["beds"], dfN["baths"], dfN["area"]
    )
]

# catalogs from CSV (so we always return real values)
CAT_PURPOSE = sorted(df["purpose"].astype(str).dropna().unique().tolist())
CAT_CITY    = sorted(df["city"].astype(str).dropna().unique().tolist())
CAT_PTYPE   = sorted(df["property_type"].astype(str).dropna().unique().tolist())
CAT_LOC     = sorted(df["location"].astype(str).dropna().unique().tolist())

# ======= NLP HELPERS =======
# Aliases → canonical (filtered to EXIST in CSV catalogs)
ALIAS_PURPOSE = {
    "For Sale": ["sale", "for sale", "sell", "buy", "purchase"],
    "For Rent": ["rent", "for rent", "rental", "lease", "to let"],
}
ALIAS_PTYPE = {
    "Upper Portion": ["upper portion","upper potion","upperportion","upper-portion","upper"],
    "Lower Portion": ["lower portion","lowerportion","lower-portion","lower"],
    "Flat": ["flat","apartment","apt"],
    "Penthouse": ["penthouse","pent house","pent-house"],
    "House": ["house","villa","home"],
    "Room": ["room","single room","1 room","one room"]
}
ALIAS_CITY = {
    "Islamabad": ["islamabad","isb"],
    "Lahore": ["lahore","lhr"],
    "Karachi": ["karachi","khi"],
    "Faisalabad": ["faisalabad","fsd"],
}

def alias_to_catalog(alias_map, catalog):
    allowed = {}
    cat_set = set(catalog)
    for canonical, syns in alias_map.items():
        if canonical in cat_set:
            allowed[canonical] = syns
    return allowed

ALIAS_PURPOSE = alias_to_catalog(ALIAS_PURPOSE, CAT_PURPOSE)
ALIAS_PTYPE   = alias_to_catalog(ALIAS_PTYPE,   CAT_PTYPE)
ALIAS_CITY    = alias_to_catalog(ALIAS_CITY,    CAT_CITY)

def numbers_from_text(txt):
    beds = baths = area_marla = None
    # bedrooms
    m = re.search(r'(\d+(?:\.\d+)?)\s*bed', txt)
    if m: beds = int(float(m.group(1)))
    # baths
    m = re.search(r'(\d+(?:\.\d+)?)\s*(bath|baths|bathroom|bathrooms|washroom|washrooms)\b', txt)
    if m: baths = int(float(m.group(1)))
    # area in marla / kanal
    m = re.search(r'(\d+(?:\.\d+)?)\s*(marla|marlas)\b', txt)
    if m: area_marla = float(m.group(1))
    m2 = re.search(r'(\d+(?:\.\d+)?)\s*(kanal|kanals)\b', txt)
    if m2 and area_marla is None:
        area_marla = float(m2.group(1)) * 20.0
    return beds or 0, baths or 0, area_marla or 0.0

def match_field(user_txt, catalog, alias_map=None):
    """alias hit → substring hit → fuzzy on normalized key."""
    if not catalog: return None
    t = user_txt.lower()

    if alias_map:
        for canonical, syns in alias_map.items():
            for s in syns:
                if s in t:
                    return canonical

    low_map = {norm(v): v for v in catalog}
    for low, orig in low_map.items():
        if low and low in t:
            return orig

    cat_keys = {nkey(v): v for v in catalog}
    pick = difflib.get_close_matches(nkey(t), list(cat_keys.keys()), n=1, cutoff=0.9)
    return cat_keys[pick[0]] if pick else None

# locations: smart matching per city + global fallback
def build_loc_index():
    by_city = {}
    for city in CAT_CITY:
        sub = df[df["city"].astype(str) == city]
        keys = {}
        for loc in sub["location"].astype(str).dropna().unique():
            k = nkey(loc)
            keys[k] = loc
            keys[k.replace("phase", "ph")] = loc
            if k.startswith("f") and k[1:].isdigit():
                keys[f"f-{k[1:]}"] = loc
        by_city[city] = keys
    all_idx = {}
    for dic in by_city.values():
        all_idx.update(dic)
    return by_city, all_idx

LOC_BY_CITY, LOC_ALL = build_loc_index()

def match_location(user_txt, city):
    t = nkey(user_txt)
    if city in LOC_BY_CITY:
        dic = LOC_BY_CITY[city]
        for k, v in dic.items():
            if k and k in t:
                return v
        pick = difflib.get_close_matches(t, list(dic.keys()), n=1, cutoff=0.92)
        if pick: return dic[pick[0]]
    for k, v in LOC_ALL.items():
        if k and k in t:
            return v
    pick = difflib.get_close_matches(t, list(LOC_ALL.keys()), n=1, cutoff=0.94)
    return LOC_ALL[pick[0]] if pick else None

# ======= PREDICTION HELPERS =======
def exact_block(purpose, city, location, ptype, beds, baths, area):
    key = make_key(purpose, city, location, ptype, beds, baths, round(area, AREA_DP))
    return df.loc[dfN["key"] == key]

def near_block(purpose, city, location, ptype, beds, baths, area):
    m = (
        (dfN["purpose"] == norm(purpose)) &
        (dfN["city"] == norm(city)) &
        (dfN["location"] == norm(location)) &
        (dfN["ptype"] == norm(ptype)) &
        (dfN["beds"] == int(beds)) &
        (dfN["baths"] == int(baths))
    )
    m &= np.abs(dfN["area"] - float(area)) <= AREA_FUZZY
    return df.loc[m]

def median_safe(s):
    s_num = pd.to_numeric(s, errors="coerce").dropna()
    return float(s_num.median()) if not s_num.empty else None

# ======= UI =======
st.title("🏡 House Price Predictor — One Line")
st.caption( "For Example : 20 marla upper portion for sale in Islamabad F-10, 3 beds 3 baths")
desc = st.text_input(
    "Enter property description:")

if st.button("Predict", use_container_width=True):
    txt = norm(desc)

    # parse numbers
    beds, baths, area = numbers_from_text(txt)

    # parse purpose / type / city using aliases + CSV catalogs
    purpose = match_field(txt, CAT_PURPOSE, ALIAS_PURPOSE)
    ptype   = match_field(txt, CAT_PTYPE,   ALIAS_PTYPE)
    city    = match_field(txt, CAT_CITY,    ALIAS_CITY)

    # parse location (depends on city; falls back to global)
    location = match_location(txt, city) if city else match_location(txt, "")

    # defaults if any missing (prevents crashes)
    purpose  = purpose  or (CAT_PURPOSE[0] if CAT_PURPOSE else "")
    ptype    = ptype    or (CAT_PTYPE[0]   if CAT_PTYPE   else "")
    city     = city     or (CAT_CITY[0]    if CAT_CITY    else "")
    location = location or (CAT_LOC[0]     if CAT_LOC     else "")
    beds     = int(beds or 0)
    baths    = int(baths or 0)
    area     = float(area or 0.0)

    if SHOW_PARSED:
        with st.expander("Parsed values (click to view)"):
            st.json({
                "Purpose": purpose,
                "City": city,
                "Location": location,
                "Property Type": ptype,
                "Bedrooms": beds,
                "Baths": baths,
                "Area (Marla)": round(area, 2),
            })

    # ---- predict: EXACT → show Actual & Predicted; else NEAR-EXACT → show both; else PPM ----
    blk = exact_block(purpose, city, location, ptype, beds, baths, area)

    if not blk.empty:
        # ✅ Exact row(s) found — show both actual & predicted from CSV
        pred_val = median_safe(blk["pred_price"]) if "pred_price" in blk.columns else None
        act_val  = median_safe(blk["actual_price"]) if "actual_price" in blk.columns else None

        st.subheader("Exact Match Found")
        if pred_val is not None:
            st.metric("Predicted Price", f"{pred_val:,.0f}")
        if act_val is not None:
            st.metric("Actual Price", f"{act_val:,.0f}")
        if pred_val is None and act_val is None:
            st.info("Row found but no price columns present.")
    else:
        # try near-exact
        blk2 = near_block(purpose, city, location, ptype, beds, baths, area)
        if not blk2.empty:
            pred_val = median_safe(blk2["pred_price"]) if "pred_price" in blk2.columns else None
            act_val  = median_safe(blk2["actual_price"]) if "actual_price" in blk2.columns else None

            st.subheader(f"Near-Exact Match (±{AREA_FUZZY} marla)")
            if pred_val is not None:
                st.metric("Predicted Price", f"{pred_val:,.0f}")
            if act_val is not None:
                st.metric("Actual Price", f"{act_val:,.0f}")
            if pred_val is None and act_val is None:
                st.info("Rows found but no price columns present.")
        else:
            # fallback to price_per_marla medians
            if "price_per_marla" in df.columns:
                # (purpose, city, location, ptype) → narrower to broader scopes
                scopes = [
                    (["purpose","city","location","ptype"], [purpose, city, location, ptype]),
                    (["purpose","city","ptype"],            [purpose, city, ptype]),
                    (["city","ptype"],                      [city, ptype]),
                    (["ptype"],                             [ptype]),
                    ([],                                    []),
                ]
                used_scope = None
                price = None
                for fields, vals in scopes:
                    mask = pd.Series(True, index=df.index)
                    for f, v in zip(fields, vals):
                        if f == "purpose":  mask &= (dfN["purpose"]  == norm(v))
                        if f == "city":     mask &= (dfN["city"]     == norm(v))
                        if f == "location": mask &= (dfN["location"] == norm(v))
                        if f == "ptype":    mask &= (dfN["ptype"]    == norm(v))
                    s = pd.to_numeric(df.loc[mask, "price_per_marla"], errors="coerce").dropna()
                    if not s.empty:
                        price = float(s.median()) * float(area)
                        used_scope = fields
                        break

                if price is None:
                    st.error("No price found. Try correcting city/location/type wording to match the CSV.")
                else:
                    st.subheader("Estimated Price")
                    st.metric("Price", f"{price:,.0f}")
                    scope_txt = " / ".join(used_scope) if used_scope else "global"
                    st.caption(f"Source: price_per_marla (scope: {scope_txt})")
            else:
                st.error("No price_per_marla column in CSV and no matching rows found.")
