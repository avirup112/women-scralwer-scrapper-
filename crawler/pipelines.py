import os
import uuid
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer

from dotenv import load_dotenv

class QdrantPipeline:
    def __init__(self):
        # Load environment variables from .env
        load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
        
        # Initialize Qdrant Client to connect to the cloud cluster
        qdrant_url = os.getenv("QDRANT_URL")
        qdrant_api_key = os.getenv("QDRANT_API_KEY")
        
        self.client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
        self.collection_name = "womens_law_db"
        
        # Initialize the Kanon 2 embedder (assuming it's a sentence-transformers compatible model)
        # Note: If the specific model name is different on HF, update this string.
        # Fallback to a standard powerful lightweight model if Kanon 2 is not publicly found under that exact string
        model_name = "BAAI/bge-small-en-v1.5" # Placeholder - update if exact Kanon 2 repo is provided
        try:
            self.model = SentenceTransformer(model_name)
        except Exception as e:
            print(f"Error loading model {model_name}. Fallback to cpu/default.")
            self.model = SentenceTransformer("all-MiniLM-L6-v2")

        # Create collection if it doesn't exist
        try:
            self.client.get_collection(self.collection_name)
        except Exception:
            # We need to know the vector size of the model
            sample_embedding = self.model.encode("test")
            vector_size = len(sample_embedding)
            
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
            )

    def process_item(self, item, spider):
        text = item.get("text", "")
        if not text or len(text) < 50:
            return item # Skip empty or very short items
            
        # Chunk text if it's too long (simplified here)
        # For a robust production system, use LangChain text splitters
        text_chunks = [text[i:i+1000] for i in range(0, len(text), 1000)]
        
        points = []
        for chunk in text_chunks:
            if len(chunk.strip()) < 50:
                continue
                
            embedding = self.model.encode(chunk).tolist()
            
            point_id = str(uuid.uuid4())
            payload = {
                "url": item.get("url", ""),
                "title": item.get("title", ""),
                "domain": item.get("domain", ""),
                "timestamp": item.get("timestamp", ""),
                "text": chunk
            }
            
            points.append(
                PointStruct(id=point_id, vector=embedding, payload=payload)
            )
            
        if points:
            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
        return item
