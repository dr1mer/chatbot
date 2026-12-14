def build_admin_request(reservation: dict) -> str:
    return (
        f"New reservation request:"
        f"Name: {reservation['name']} "
        f"Car number: {reservation['car_number']} "
        f"Period: {reservation['period']} "
        f"Reply YES to approve or NO to refuse."
    )

def interpret_admin_reply(reply: str) -> bool:
    return reply.strip().lower() in ("yes", "y", "approve", "approved")