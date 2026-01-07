import streamlit as st
import pandas as pd

from services.template import list_templates, get_template_by_id
from services.scrape import scrape_url


st.set_page_config(page_title="CMS Template Builder", layout="wide")

# -----------------------------
# Batch upload header contract (Lenient mode)
# -----------------------------
REQUIRED_BATCH_HEADERS = [
    "sku",
    "ean",
    "shipping_weight",
    "color",
    "product_type",
    "url1",
]

OPTIONAL_BATCH_HEADERS = [
    "url2",
    "url3",
]

# -----------------------------
# Shared search trigger (persists across reruns)
# -----------------------------
if "search_triggered" not in st.session_state:
    st.session_state.search_triggered = False

st.title("CMS Template Builder")

# -----------------------------
# Load templates
# -----------------------------
templates = list_templates()

if not templates:
    st.warning("No templates found in /schemas. Add at least one *.json file.")
    st.stop()

template_name_to_id = {t.name: t.id for t in templates}

selected_name = st.selectbox(
    "Select an attribute set (template)",
    options=["-- Select --"] + list(template_name_to_id.keys()),
)

if selected_name == "-- Select --":
    st.info("Select a template to view its attribute headers.")
    st.stop()

selected_template = get_template_by_id(template_name_to_id[selected_name])

# -----------------------------
# Mode selector
# -----------------------------
mode = st.radio(
    "Mode",
    options=["Single SKU", "Batch (Excel upload)"],
    horizontal=True,
)
st.divider()

run_search = False
batch_df = None
url1 = ""

# -----------------------------
# Single SKU mode
# -----------------------------
if mode == "Single SKU":
    st.subheader("Single SKU Input")

    col1, col2, col3 = st.columns(3)
    with col1:
        sku = st.text_input("SKU")
        ean = st.text_input("EAN")
    with col2:
        shipping_weight = st.text_input("Shipping Weight")
        color = st.text_input("Color")
    with col3:
        product_type = st.text_input("Product Type")

    url1 = st.text_input("Product URL 1")
    url2 = st.text_input("Product URL 2")
    url3 = st.text_input("Product URL 3")

    run_search = st.button("Search", type="primary")
    if run_search:
        st.session_state.search_triggered = True

    if run_search and not url1.strip():
        st.error("For Single SKU mode, Product URL 1 is required before Search.")
        st.stop()

    st.divider()

# -----------------------------
# Batch mode
# -----------------------------
if mode == "Batch (Excel upload)":
    st.subheader("Batch Upload")

    uploaded_file = st.file_uploader(
        "Upload Excel file (sku, ean, shipping_weight, color, product_type, url1, url2, url3)",
        type=["xlsx"],
    )

    if uploaded_file:
        df = pd.read_excel(uploaded_file)
        cols = [str(c).strip() for c in df.columns]

        missing_required = [h for h in REQUIRED_BATCH_HEADERS if h not in cols]
        missing_optional = [h for h in OPTIONAL_BATCH_HEADERS if h not in cols]

        if missing_required:
            st.error(f"Missing required headers: {missing_required}")
            st.stop()

        if missing_optional:
            st.warning(f"Missing optional headers (will be treated as blank): {missing_optional}")

        st.success("Headers OK. Preview (first 5 rows):")
        st.dataframe(df.head(5))

        batch_df = df

        run_search = st.button("Search", type="primary")
        if run_search:
            st.session_state.search_triggered = True

    else:
        run_search = st.button("Search", type="primary")
        if run_search:
            st.session_state.search_triggered = True
            st.error("For Batch mode, upload a valid Excel file before Search.")
            st.stop()

# -----------------------------
# Results section
# -----------------------------
left, right = st.columns([1, 2])

with left:
    st.subheader("Attribute Headers")
    st.caption(f"Template: {selected_template.name} ({selected_template.id})")
    st.write(selected_template.attributes)

with right:
    st.subheader("Results")

    if not st.session_state.search_triggered:
        st.info("Enter inputs and click Search to generate the attribute table.")
    else:
        st.success("Search clicked. Scraping URL1 (stub)...")

        scrape_target_url = (
            url1 if mode == "Single SKU" else str(batch_df.iloc[0]["url1"])
        )

        result1 = scrape_url(scrape_target_url)
        st.write(
            {
                "url": result1.url,
                "site": result1.site_key,
                "method": result1.method_used,
                "text_length": len(result1.text),
            }
        )

        st.dataframe(
            pd.DataFrame(
                {
                    "Attribute Header": selected_template.attributes,
                    "URL1 Value": [""] * len(selected_template.attributes),
                    "URL2 Value": [""] * len(selected_template.attributes),
                    "URL3 Value": [""] * len(selected_template.attributes),
                    "Final Value": [""] * len(selected_template.attributes),
                }
            )
        )
