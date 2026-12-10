from langchain_openai import ChatOpenAI
from pathlib import Path
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import os
import time

# Documento contra el que se verifican las afirmaciones
RUTA_DOCUMENTO = Path(__file__).resolve().parent.parent / "documentos_de_prueba" / "informe"

def parse_numbered_list(text):
    claims = text.splitlines()
    return claims

def calcular_metricas(prompt_tokens,completion_tokens,tokens_cacheados):


    costo_token_entrada=4/10**6
    costo_token_salida=16/10**6
    costo_token_cacheados=1/10**6
    costo_final=costo_token_entrada*prompt_tokens+costo_token_salida*completion_tokens+costo_token_cacheados*tokens_cacheados
    return costo_final

def extraer_claims(response,llm:ChatOpenAI):
    prompt = f"""
    You are a claim extraction system.

    Extract all factual, verifiable claims from the answer below.
    Split compound sentences into atomic claims.
    Ignore opinions and vague language.
    Return a list, each claim in one line.

    Answer:
    {response}
    """
    out = llm.invoke(prompt).content
    print(out)
    return parse_numbered_list(out)

def extract_context_from_file(claims, llm:ChatOpenAI):
    document_text = RUTA_DOCUMENTO.read_text(encoding="utf-8")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=50
    )

    docs = text_splitter.create_documents([document_text])
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    vectorstore = FAISS.from_documents(docs, embeddings)
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )
    results = []
    for claim in claims:
        contexts = retriever.invoke(claim)
        veredicto = judge_claim(llm, claim, contexts)
        time.sleep(1)
        results.append({
            "claim": claim,
            "verdict": veredicto
        })

    return results

def judge_claim(llm:ChatOpenAI, claim, contexts):
    print("El claim es",claim)
    document = "\n\n".join(c.page_content for c in contexts)

    prompt = f"""
    You are a factuality evaluator.

    Rules:
    - Use ONLY the provided document.
    - Do NOT use prior knowledge.
    - If the document does not explicitly support the claim, answer UNDECIDABLE.
    - If the document contradicts the claim, answer UNSUPPORTED.
    - Do not explain your answer.

    Claim:
    {claim}

    Document:
    {document}

    Answer ONLY one of:
    SUPPORTED
    UNSUPPORTED
    UNDECIDABLE
    """

    out = llm.invoke(prompt).content
    print(out)
    return out

def compute_groundedness_metrics(results):
    """
    results: list of dicts
    [
        {"claim": "...", "verdict": "SUPPORTED"},
        {"claim": "...", "verdict": "UNSUPPORTED"},
        {"claim": "...", "verdict": "UNDECIDABLE"},
    ]
    """

    total = len(results)

    counts = {
        "SUPPORTED": 0,
        "UNSUPPORTED": 0,
        "UNDECIDABLE": 0
    }

    for r in results:
        verdict = r["verdict"].strip().strip(".").upper()
        # una respuesta fuera de formato se cuenta como no decidible
        counts[verdict if verdict in counts else "UNDECIDABLE"] += 1

    groundedness = counts["SUPPORTED"] / total if total > 0 else 0.0
    hallucination_score = counts["UNSUPPORTED"] / total if total > 0 else 0.0

    return {
        "total_claims": total,
        "grounded_claims": counts["SUPPORTED"],
        "unsupported_claims": counts["UNSUPPORTED"],
        "undecidable_claims": counts["UNDECIDABLE"],
        "groundedness": groundedness,
        "hallucination_score": hallucination_score
    }


def calcular_groundness(respuesta, llm:ChatOpenAI):
    """Extrae las afirmaciones de la respuesta y las contrasta con el documento de prueba."""
    claims = [c.strip() for c in extraer_claims(respuesta, llm) if c.strip()]
    metricas = compute_groundedness_metrics(extract_context_from_file(claims, llm))
    print(f"Métricas de groundedness: {metricas}")
    return metricas
