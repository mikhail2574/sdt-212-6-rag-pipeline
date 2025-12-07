import os
import weaviate
from weaviate.classes.init import Auth
from weaviate.classes.config import Property, DataType, Configure

WEAVIATE_URL = ""
WEAVIATE_API_KEY = ""

COLLECTION_NAME = "RestaurantDoc"

# 1) Connect to Weaviate Cloud (v4 API)
client = weaviate.connect_to_weaviate_cloud(
    cluster_url=WEAVIATE_URL,
    auth_credentials=Auth.api_key(WEAVIATE_API_KEY),
)

# 2) Create collection if not exists
existing = [c.name for c in client.collections.list_all()]

if COLLECTION_NAME not in existing:
    restaurants = client.collections.create(
        name=COLLECTION_NAME,
        properties=[
            Property(name="content", data_type=DataType.TEXT),
            Property(name="source", data_type=DataType.TEXT),
            Property(name="section", data_type=DataType.TEXT),
        ],
        # Every available vectorizer from Weaviate
        vector_config=Configure.Vectors.text2vec_weaviate(),
    )
else:
    restaurants = client.collections.get(COLLECTION_NAME)

# 3) Read files from ./data and load them as objects
DATA_DIR = "./data"

for filename in os.listdir(DATA_DIR):
    if not (filename.endswith(".md") or filename.endswith(".txt")):
        continue

    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read().strip()

    restaurants.data.insert(
        {
            "content": content,
            "source": filename,
            "section": "menu_and_description",
        }
    )

print("Ingestion done.")

client.close()
