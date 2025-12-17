from langchain_openai import ChatOpenAI
from pathlib import Path
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import os
import time
from ragas.metrics import faithfulness
from ragas import evaluate
from datasets import Dataset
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
    Return a list, separated by commas.

    Answer:
    {response}
    """
    out = llm.invoke(prompt).content
    print(out)
    return parse_numbered_list(out)

def extract_context_from_file(claims):
    api_key ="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" 
    txt_path = "C:\\Users\\poked\\Documents\\CODIGOS\\HACKATON\\Hackaton2025\\documentos_de_prueba\\informe"
    document_text = Path(txt_path).read_text(encoding="utf-8")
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
    claim = "GPT-4 was released in 2023"

    contexts = retriever.invoke(claim)
    print(f"Los contextos son {contexts}")
    #FASE DE DECISION
    llm = ChatOpenAI(model_name = "gpt-4o-mini", openai_api_key=api_key, temperature=0.7,
    base_url = "https://models.inference.ai.azure.com")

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
        verdict = r["verdict"].upper()
        if verdict in counts:
            counts[verdict] += 1
        else:
            raise ValueError(f"Unknown verdict: {verdict}")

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


def calcular_groundness():
    data = {
    "question": [
        "Who is the CEO of NovaSphere Solutions?"
    ],
    "answer": [
        "Elena Rodríguez is the CEO and founder of NovaSphere Solutions."
    ],
    "contexts": [[
        "Elena Rodríguez | Dirección | CEO / Fundadora | 6 años"
    ]]
}

    dataset = Dataset.from_dict(data)

    result = evaluate(
        dataset,
        metrics=[faithfulness]
    )

    print(result)



claims = [
    # --- SOPORTADOS ---
    "Elena Rodríguez is the CEO and founder of NovaSphere Solutions",
    "Marcos T. Villalobos works as CTO in the Engineering department",
    "Lucía Méndez works in the UI/UX Design department",
    "Samuel Ricci develops predictive AI models for market analysis",
    "The internal employee report was generated on December 17, 2025",

    # --- FALSOS ---
    "NovaSphere Solutions has an employee working as Chief Financial Officer",
    "Adrián Kostas works in the Engineering department",
    "Valeria Holzer is responsible for marketing automation",
    "The company has more than 20 employees listed in the report",

    # --- INDECIDABLE ---
    "NovaSphere Solutions operates offices in North America"
]

results=extract_context_from_file(claims)
resultado_final=compute_groundedness_metrics(results)
print(resultado_final)
