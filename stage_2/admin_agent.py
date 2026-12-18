def build_admin_request(reservation: dict) -> str:
    return (
        f"New reservation request:\n"
        f"Name: {reservation['name']}\n"
        f"Car number: {reservation['car_number']}\n"
        f"Period: {reservation['period']}\n"
        f"Reply YES to approve or NO to refuse."
    )

def interpret_admin_reply(reply: str) -> bool:
    return reply.strip().lower() in ("yes", "y", "approve", "approved")