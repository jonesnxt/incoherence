"""
Semantic similarity API using BGE embeddings.
"""

import re
import torch
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim


def strip_xml_tags(text: str) -> str:
    """Remove all XML/HTML tags from text."""
    return re.sub(r'<[^>]+>', '', text)


def get_device() -> str:
    """Get the best available device (MPS for Mac, CUDA for NVIDIA, else CPU)."""
    if torch.backends.mps.is_available():
        return "mps"
    elif torch.cuda.is_available():
        return "cuda"
    return "cpu"


# Global model instance
model: SentenceTransformer | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model on startup, cleanup on shutdown."""
    global model
    device = get_device()
    print(f"Loading model on device: {device}")
    model = SentenceTransformer("BAAI/bge-large-en-v1.5", device=device)
    print("Model loaded successfully")
    yield
    model = None


app = FastAPI(
    title="Coherence API",
    description="Calculate progressive semantic similarity as tokens are added",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class SentenceRequest(BaseModel):
    sentence: str


class SegmentSimilarity(BaseModel):
    segment: str
    similarity: float
    individual_similarity: float


class AnalysisResponse(BaseModel):
    segments: list[SegmentSimilarity]


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_sentence(request: SentenceRequest):
    """
    Analyze text by calculating similarity of progressive sentence sequences.
    
    Returns similarity scores comparing:
    - Each progressive prefix to the full text (progressive coherence)
    - Each individual sentence to the full text (individual relevance)
    """
    # Split on sentence-ending punctuation (. ? !), preserving the punctuation
    parts = re.split(r'([.?!])', request.sentence)
    
    # Pair each segment with its punctuation mark
    segments = []
    for i in range(0, len(parts) - 1, 2):
        text = strip_xml_tags(parts[i]).strip()
        punct = parts[i + 1] if i + 1 < len(parts) else "."
        if text:
            segments.append(text + punct)
    
    # Combine segments that are just a number and punctuation with the following segment
    # (handles numbered lists like "1. First item. 2. Second item.")
    combined_segments = []
    i = 0
    while i < len(segments):
        segment = segments[i]
        # Check if segment is just a number followed by punctuation (e.g., "1.", "42.")
        if re.match(r'^\d+[.?!]$', segment.strip()) and i + 1 < len(segments):
            # Combine with the next segment (use the original punctuation before the number)
            combined_segments.append(segment.strip()[:-1] + ". " + segments[i + 1])
            i += 2
        else:
            combined_segments.append(segment)
            i += 1
    segments = combined_segments
    
    if len(segments) == 0:
        return AnalysisResponse(segments=[])
    
    # Build progressive text sequences (segments already have punctuation)
    progressive_texts = [" ".join(segments[:i]) for i in range(1, len(segments) + 1)]
    full_text = progressive_texts[-1]
    
    # Individual sentences (already have punctuation)
    individual_texts = segments
    
    # Encode all at once: progressive texts + individual sentences + full text
    all_texts = progressive_texts + individual_texts
    embeddings = model.encode(all_texts)
    
    # Split embeddings
    progressive_embeddings = embeddings[:len(progressive_texts)]
    individual_embeddings = embeddings[len(progressive_texts):]
    full_embedding = progressive_embeddings[-1]
    
    # Calculate similarities
    results = []
    for i in range(len(segments)):
        progressive_sim = cos_sim(progressive_embeddings[i], full_embedding).item()
        individual_sim = cos_sim(individual_embeddings[i], full_embedding).item()
        results.append(SegmentSimilarity(
            segment=segments[i],
            similarity=progressive_sim,
            individual_similarity=individual_sim
        ))
    
    return AnalysisResponse(segments=results)


@app.get("/health")
async def health_check():
    """Check if the API is running and the model is loaded."""
    return {"status": "healthy", "model_loaded": model is not None}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
