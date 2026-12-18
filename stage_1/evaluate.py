import time
from retriever import get_retriever

# Each question has a list of "facts". A good answer needs ALL of them.
# Every fact is a keyword that must appear in the retrieved text.
# IMPORTANT: use the exact words from data/parking_knowledge.txt.
TEST_QUESTIONS = [
    # Core info
    ("What are the opening hours?", ["opening hours"]),
    ("How much does parking cost?", ["price"]),
    ("Where is the parking located?", ["location"]),

    # Capacity and accessibility
    ("How many parking spots are there?", ["50 standard spots"]),
    ("Are there accessible spots?", ["accessible"]),
    ("What is the maximum vehicle height?", ["height"]),

    # Pricing details
    ("Is there a free period?", ["free"]),
    ("What is the lost ticket fee?", ["lost ticket"]),
    ("How much is a monthly pass?", ["monthly pass"]),

    # Facilities and services
    ("Is there an EV charging station?", ["charging"]),
    ("Can I park a bicycle?", ["bicycle"]),
    ("What payment methods are accepted?", ["payment"]),

    # Rules and policies
    ("Can I park overnight?", ["overnight"]),
    ("When is the office open?", ["office"]),
]

def evaluate():
    recalls = []
    latencies = []
    problems = [] 

    with get_retriever(k=3) as retriever:  # facts must appear in the top-3 chunks
        for question, facts in TEST_QUESTIONS:
            start = time.time()
            docs = retriever.invoke(question)
            latencies.append(time.time() - start)

            combined = " ".join(d.page_content.lower() for d in docs)
            missing = [f for f in facts if f.lower() not in combined]

            recalls.append((len(facts) - len(missing)) / len(facts))
            if missing:
                problems.append((question, missing))

    recall = sum(recalls) / len(recalls)
    avg_latency = sum(latencies) / len(latencies)

    print(f"Recall@3: {recall:.2f}")
    print(f"Average latency: {avg_latency:.3f}s")
    if problems:
        print("Questions with missing facts:")
        for q, missing in problems:
            print(f"  - {q}  (missing: {', '.join(missing)})")

if __name__ == "__main__":
    evaluate()