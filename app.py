# app.py - FULLY WORKING with elasticsearch 8.11.0 (NO elasticsearch_dsl)
import streamlit as st
import pandas as pd
from elasticsearch import Elasticsearch
import plotly.express as px
import json

# Page config
st.set_page_config(page_title="ES Products Search", layout="wide")

# Connect to ES
@st.cache_resource
def init_es():
    return Elasticsearch(
        ['http://localhost:9200'],
        basic_auth=('elastic', 'elastic')
    )

es = init_es()

# Check connection
if not es.ping():
    st.error("Elasticsearch not running! Start with: `docker compose up -d`")
    st.stop()

st.title("Products Search Demo")
st.markdown("Search 10000+ fake products using **Elasticsearch 8.11.0**")

# Sidebar
st.sidebar.header("Filters")
query = st.sidebar.text_input("Search (name/description):", "wireless")
categories = st.sidebar.multiselect(
    "Category", 
    ['Electronics', 'Books', 'Clothing', 'Home & Garden', 'Sports'],
    default=['Electronics']
)
min_price, max_price = st.sidebar.slider("Price ($)", 0.0, 1000.0, (0.0, 1000.0), 10.0)

# Build ES query
def build_search(page=1, size=20):
    body = {
        "from": (page-1) * size,
        "size": size,
        "query": {"bool": {"must": [], "filter": []}},
        "aggs": {
            "by_category": {"terms": {"field": "category"}},
            "avg_price": {"avg": {"field": "price"}}
        }
    }

    # Text search
    if query:
        body["query"]["bool"]["must"].append({
            "multi_match": {
                "query": query,
                "fields": ["name^2", "description"]
            }
        })

    # Category filter
    if categories:
        body["query"]["bool"]["filter"].append({"terms": {"category": categories}})

    # Price range
    body["query"]["bool"]["filter"].append({
        "range": {"price": {"gte": min_price, "lte": max_price}}
    })

    return body

# Perform search
if st.sidebar.button("Search", type="primary"):
    search_body = build_search()
    response = es.search(index="products_demo", body=search_body)

    # Results
    hits = response['hits']['hits']
    total = response['hits']['total']['value']

    df = pd.DataFrame([hit['_source'] for hit in hits])
    if not df.empty:
        df['score'] = [hit['_score'] for hit in hits]
        df = df[['name', 'category', 'price', 'rating', 'score']]

    col1, col2 = st.columns([3, 1])
    with col1:
        st.metric("Total Results", total)
    with col2:
        page = st.number_input("Page", 1, max(1, (total//20)+1), 1)
        search_body = build_search(page=page)
        response = es.search(index="products_demo", body=search_body)
        hits = response['hits']['hits']
        df = pd.DataFrame([hit['_source'] for hit in hits])
        if not df.empty:
            df['score'] = [hit['_score'] for hit in hits]
            df = df[['name', 'category', 'price', 'rating', 'score']]

    if not df.empty:
        st.dataframe(df, use_container_width=True)

        # Aggregations
        st.subheader("Aggregations")

        # Category counts
        cat_buckets = response['aggregations']['by_category']['buckets']
        if cat_buckets:
            cat_df = pd.DataFrame(cat_buckets)
            fig = px.bar(cat_df, x='key', y='doc_count', title="Products by Category")
            st.plotly_chart(fig, use_container_width=True)

        # Avg price
        avg_price = response['aggregations']['avg_price']['value']
        if avg_price:
            st.metric("Average Price", f"${avg_price:.2f}")
    else:
        st.info("No results found.")

st.markdown("---")
st.caption("Built with Streamlit + Elasticsearch 8.11.0 (no `elasticsearch_dsl`)")