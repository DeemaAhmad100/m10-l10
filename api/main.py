import os

from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    Depends,
    HTTPException
)

from fastapi.middleware.cors import CORSMiddleware

from neo4j import GraphDatabase
import weaviate

import spacy

from sentence_transformers import SentenceTransformer

from transformers import pipeline


from .deps import (
    get_nlp,
    get_session,
    get_weaviate,
    get_embedder,
    get_generator
)

from .models import (
    ExtractRequest,
    ExtractResponse,
    HealthResponse,
    KGRequest,
    KGResponse,
    RAGRequest,
    RAGResponse,
    ReadyDetail
)

from .nlp import extract_entities

from .kg import run_kg_query

from .rag import answer_question



@asynccontextmanager
async def lifespan(app: FastAPI):

    app.state.neo4j = GraphDatabase.driver(
        os.getenv(
            "NEO4J_URI",
            "bolt://localhost:7687"
        ),
        auth=(
            os.getenv(
                "NEO4J_USER",
                "neo4j"
            ),
            os.getenv(
                "NEO4J_PASSWORD",
                "password"
            )
        )
    )


    app.state.weaviate = weaviate.Client(
        os.getenv(
            "WEAVIATE_URL",
            "http://localhost:8080"
        )
    )


    app.state.nlp = spacy.load(
        "en_core_web_sm"
    )


    app.state.embedder = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )


    app.state.generator = pipeline(
        "text2text-generation",
        model="google/flan-t5-base"
    )


    yield


    app.state.neo4j.close()



app = FastAPI(
    title="M10 Recipe Service",
    lifespan=lifespan
)



app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv(
            "WEB_ORIGIN",
            "http://localhost:3000"
        )
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.post(
    "/extract",
    response_model=ExtractResponse
)
def extract(
    req: ExtractRequest,
    nlp=Depends(get_nlp)
):

    return ExtractResponse(
        entities=extract_entities(
            nlp,
            req.text
        )
    )



@app.post(
    "/kg/query",
    response_model=KGResponse
)
def kg_query(
    req: KGRequest,
    session=Depends(get_session)
):

    try:

        return run_kg_query(
            req.question,
            session
        )

    except Exception as e:

        raise HTTPException(
            status_code=422,
            detail={
                "reason":
                "unsupported_question",
                "supported_patterns":[]
            }
        )



@app.post(
    "/rag/answer",
    response_model=RAGResponse
)
def rag_answer(
    req:RAGRequest,
    weaviate_client=Depends(get_weaviate),
    generator=Depends(get_generator),
    embedder=Depends(get_embedder)
):

    return answer_question(
        req.question,
        req.k,
        weaviate_client,
        embedder,
        generator
    )



@app.get(
    "/healthz",
    response_model=HealthResponse
)
def healthz():

    return HealthResponse(
        status="ok"
    )



@app.get(
    "/readyz"
)
def readyz(
    session=Depends(get_session),
    weaviate_client=Depends(get_weaviate)
):

    neo = False
    wea = False


    try:
        session.run(
            "RETURN 1 AS ok"
        )
        neo = True

    except:
        pass



    try:

        wea = weaviate_client.is_ready()

    except:
        pass



    if not neo or not wea:

        raise HTTPException(
            status_code=503,
            detail={
                "neo4j":neo,
                "weaviate":wea
            }
        )


    return {
        "neo4j":neo,
        "weaviate":wea
    }