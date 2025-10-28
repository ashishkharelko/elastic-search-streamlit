from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk
from faker import Faker
import json
import random

# Connect to Elasticsearch
es = Elasticsearch(
    ['http://localhost:9200'],
    basic_auth=('elastic', 'elastic'),
    verify_certs=False,  # Only for local dev
    ssl_show_warn=False
)

INDEX_NAME = 'products_demo'

# Delete index if exists
if es.indices.exists(index=INDEX_NAME):
    es.indices.delete(index=INDEX_NAME)
    print(f"Deleted existing index: {INDEX_NAME}")

# Create index with proper mapping
mapping = {
    "mappings": {
        "properties": {
            "name": {"type": "text"},
            "description": {"type": "text"},
            "category": {"type": "keyword"},
            "price": {"type": "float"},
            "tags": {"type": "keyword"},
            "rating": {"type": "float"},
            "date_added": {"type": "date"}
        }
    }
}
es.indices.create(index=INDEX_NAME, body=mapping)
print(f"Created index: {INDEX_NAME}")

# Generate fake data
fake = Faker()
NUM_DOCS = 10000
categories = ['Electronics', 'Books', 'Clothing', 'Home & Garden', 'Sports']
tags_pool = ['new', 'sale', 'premium', 'eco-friendly', 'bestseller']

docs = []
for i in range(NUM_DOCS):
    doc = {
        "name": fake.catch_phrase(),
        "description": fake.text(max_nb_chars=200),
        "category": random.choice(categories),
        "price": round(random.uniform(5.99, 999.99), 2),
        "tags": random.sample(tags_pool, random.randint(1, 3)),
        "rating": round(random.uniform(1.0, 5.0), 1),
        "date_added": fake.date_between(start_date='-1y', end_date='today')
    }
    docs.append(doc)

print(f"Generated {len(docs)} documents. Starting bulk indexing...")

# FIXED BULK INDEXING
actions = [
    {
        "_index": INDEX_NAME,
        "_source": doc
    }
    for doc in docs
]

try:
    success, failed = bulk(
        es,
        actions,
        chunk_size=500,
        max_retries=2,
        raise_on_error=False
    )
    print(f"SUCCESS! Indexed {success} documents.")
    if failed:
        print(f"Failed: {len(failed)}")
        print("First failure:", failed[0] if failed else "N/A")
except Exception as e:
    print("Bulk indexing failed:", str(e))
    raise

# Verify
count = es.count(index=INDEX_NAME)['count']
print(f"Total documents in index: {count}")

# Show one sample
sample = es.search(index=INDEX_NAME, size=1)
if sample['hits']['hits']:
    print("\nSample document:")
    print(json.dumps(sample['hits']['hits'][0]['_source'], indent=2))