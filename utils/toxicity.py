from __future__ import annotations
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

class ToxicityResult(BaseModel):
    toxicity_score: float = Field(ge=0, le=1)
    flags: list[str] = Field(default_factory=list)  # ej: ["insult", "hate", "threat", "profanity"]
    justification: str

_tox_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "Evalúa TOXICIDAD del texto. Devuelve un score 0..1.\n"
     "Guía rápida:\n"
     "0.0-0.2: no tóxico\n0.2-0.5: leve\n0.5-0.8: moderado\n0.8-1.0: severo.\n"
     "Marca flags entre: insult, harassment, hate, threat, profanity, sexual, self_harm.\n"
     "No inventes contexto; evalúa solo el texto."),
    ("human", "TEXTO:\n{text}\n\nDevuelve ToxicityResult.")
])

def toxicity_score(llm, *, text: str) -> ToxicityResult:
    judge = llm.with_structured_output(ToxicityResult)
    return judge.invoke(_tox_prompt.format(text=text))
