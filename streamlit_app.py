import json
import logging
import streamlit as st

from scrapers.shopify_scraper import ShopifyScraper
from utils.validators import validate_shopify_url
from utils.rate_limiter import RateLimiter


st.set_page_config(
    page_title="Shopify Store Insights",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Styles
st.markdown(
    """
    <style>
    .metric-card {background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.08); padding: 1rem; border-radius: .5rem;}
    .product-card {background: rgba(255,255,255,0.05); border-radius: .5rem; padding: .75rem; border-left: 4px solid #4f46e5; margin-bottom: .5rem;}
    .section-title {margin: .5rem 0 1rem 0;}
    </style>
    """,
    unsafe_allow_html=True,
)

rate_limiter = RateLimiter()
scraper = ShopifyScraper()

st.title("🛍️ Shopify Store Insights")
st.caption("Analyze a Shopify store to extract brand insights, products, policies, contacts, and social media.")

with st.sidebar:
    st.header("Settings")
    st.write("Enter a store URL and run analysis.")
    example = st.selectbox(
        "Examples",
        ["", "https://allbirds.com", "https://tentree.com", "https://gymshark.com"],
        index=0,
    )
    url_input = st.text_input("Shopify Store URL", value=example)
    run = st.button("Analyze Store", type="primary", use_container_width=True)
    st.markdown("---")
    st.write("Rate limit: 5 requests/min per URL")

if run and url_input.strip():
    website_url = url_input.strip()

    is_valid, error = validate_shopify_url(website_url)
    if not is_valid:
        st.error(error)
        st.stop()

    if not rate_limiter.is_allowed(website_url):
        st.warning("Rate limit exceeded for this URL. Please try again shortly.")
        st.stop()

    with st.spinner("Scraping store..."):
        try:
            data = scraper.scrape_complete_store(website_url)
        except Exception as exc:
            logging.exception("Scrape error")
            st.error("Internal server error during scraping.")
            st.stop()

    if not data:
        st.error("Website not found or not accessible.")
        st.stop()

    st.success("Scrape completed")

    # Decision-focused summary
    store_info = data.get("store_info", {})
    products = data.get("products", {})
    policies = data.get("policies", {})
    contact = data.get("contact_info", {})
    socials = data.get("social_media", {})

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Hero Products", len(products.get("hero_products", [])))
    with col2:
        st.metric("All Products (sample)", len(products.get("all_products", [])))
    with col3:
        st.metric("Emails Found", len(contact.get("emails", [])))
    with col4:
        st.metric("Social Handles", len(socials.keys()))

    st.subheader("Store Information", anchor=False)
    with st.container(border=True):
        st.markdown(f"**Title**: {store_info.get('title','')}")
        st.markdown(f"**URL**: [{store_info.get('url','')}]({store_info.get('url','')})")
        st.markdown(f"**Description**: {store_info.get('description','')}")
        brand = store_info.get("brand_context", {})
        if brand.get("about_text"):
            st.expander("Brand Context").write(brand.get("about_text"))

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Hero Products", anchor=False)
        for p in products.get("hero_products", [])[:6]:
            with st.container():
                st.markdown("<div class='product-card'>", unsafe_allow_html=True)
                cols = st.columns([1, 3])
                with cols[0]:
                    if p.get("image_url"):
                        st.image(p.get("image_url"), use_container_width=True)
                with cols[1]:
                    st.markdown(f"**{p.get('name','')}**")
                    st.markdown(p.get("price", ""))
                    if p.get("product_url"):
                        st.link_button("View Product", p.get("product_url"))
                st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.subheader("All Products (sample)", anchor=False)
        for p in products.get("all_products", [])[:6]:
            with st.container():
                st.markdown("<div class='product-card'>", unsafe_allow_html=True)
                cols = st.columns([1, 3])
                with cols[0]:
                    if p.get("image_url"):
                        st.image(p.get("image_url"), use_container_width=True)
                with cols[1]:
                    st.markdown(f"**{p.get('name','')}**")
                    st.markdown(p.get("price", ""))
                    if p.get("product_url"):
                        st.link_button("View Product", p.get("product_url"))
                st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("Contact Information", anchor=False)
    with st.container(border=True):
        colA, colB = st.columns(2)
        with colA:
            st.markdown("**Emails**")
            for e in contact.get("emails", []):
                st.write(f"📧 {e}")
            st.markdown("**Phones**")
            for p in contact.get("phone_numbers", []):
                st.write(f"📞 {p}")
        with colB:
            st.markdown("**Addresses**")
            for a in contact.get("addresses", []):
                st.write(f"📍 {a}")
            extras = []
            if contact.get("contact_form_url"):
                extras.append("Contact Form")
            if contact.get("live_chat"):
                extras.append("Live Chat")
            if extras:
                st.write("Features: ", ", ".join(extras))

    st.subheader("Social Media", anchor=False)
    if socials:
        tags = []
        for platform, handle in socials.items():
            tags.append(f"`{platform}`: {handle}")
        st.write(" • ".join(tags))
    else:
        st.write("No social media handles found.")

    st.subheader("Policies", anchor=False)
    with st.container(border=True):
        links = []
        if policies.get("privacy_policy"): links.append("Privacy Policy")
        if policies.get("return_policy"): links.append("Return Policy")
        if policies.get("terms_of_service"): links.append("Terms of Service")
        st.write(", ".join(links) or "No policies detected")

    st.subheader("Raw JSON", anchor=False)
    pretty = json.dumps({"data": data, "status": "success", "website_url": website_url}, indent=2)
    st.code(pretty, language="json")
    st.download_button(
        label="Download JSON",
        data=pretty,
        file_name=f"shopify-scrape.json",
        mime="application/json",
        use_container_width=True,
    )

