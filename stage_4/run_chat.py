from graph import graph
from langgraph.types import Command
import uuid

config = {"configurable": {"thread_id": str(uuid.uuid4())}}

def run():
    print("====Welcome to the Parking reservation system====")
    print("How can I assist you?")
    print("Type 'quit' to exit.")

    while True:
        msg = input("You: ").strip()
        if msg.lower() == "quit":
            break

        result = graph.invoke({"user_message": msg}, config=config)
        print("Bot:", result.get("final_answer", ""))

        state = graph.get_state(config)
        if state.next and "admin" in state.next:
            # Extract the request text from the interrupt payload
            payload = state.tasks[0].interrupts[0].value
            request_text = payload.get("request", payload) if isinstance(payload, dict) else payload
            print("\n--- Admin request ---")
            print(request_text)
            print("--- End admin request ---\n")

            decision = input("Admin (yes/no): ").strip().lower()
            resume = {"approved": decision in ("yes", "y", "approve", "approved")}

            result = graph.invoke(Command(resume=resume), config=config)
            print("Bot:", result.get("final_answer", ""))

if __name__ == "__main__":
    run()