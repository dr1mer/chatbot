from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from retriever import get_retriever
from guardrails import sanitize

llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a parking assistant. Use the context below to answer. "
     "If the answer is not in the context, say you are sorry but you can't help with it.\n\n"
     "Context:\n{context}"),
    ("human", "{question}"),
])

def answer(question: str) -> str:
    with get_retriever(k=3) as retriever:
        docs = retriever.invoke(question)
    context = "\n\n".join(d.page_content for d in docs)

    chain = PROMPT | llm
    response = chain.invoke({"context": context, "question": question})
    return sanitize(response.text)   #Gemini 3 series models return a list of content, so we need to use .text