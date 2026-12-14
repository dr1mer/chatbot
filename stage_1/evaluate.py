import time
from retriever import get_retriever

TEST_QUESTIONS = [
    ("What are the opening hours?", "opening hours"),
    ("How much does parking cost?", "price"),
    ("Where is the parking located?", "location"),
]

def evaluate():
    hits = 0
    latencies = []

    with get_retriever(k=3) as retriever:
        for question, expected_keyword in TEST_QUESTIONS:
            start = time.time()
            docs = retriever.invoke(question)
            latencies.append(time.time() - start)
            combined = " ".join(d.page_content.lower() for d in docs)
            if expected_keyword in combined:
                hits += 1

    recall_at_k = hits / len(TEST_QUESTIONS)
    avg_latency = sum(latencies) / len(latencies)

    print(f"Recall@3: {recall_at_k:.2f}")
    print(f"Average latency: {avg_latency:.3f}s")

if __name__ == "__main__":
    evaluate()