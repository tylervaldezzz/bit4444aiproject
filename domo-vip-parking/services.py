def draw_one(cursor):
    """Award one open spot to a randomly selected, paid-up waitlist member."""
    cursor.execute(
        """
        SELECT id, spot_code
        FROM parking_spots
        WHERE status = 'available'
        ORDER BY id
        LIMIT 1 FOR UPDATE
        """
    )
    spot = cursor.fetchone()
    if spot is None:
        return None

    cursor.execute(
        """
        SELECT id, employee_id
        FROM waitlist_entries
        WHERE status = 'active' AND expires_at > NOW()
        ORDER BY RAND()
        LIMIT 1 FOR UPDATE
        """
    )
    member = cursor.fetchone()
    if member is None:
        return None

    cursor.execute(
        """
        UPDATE parking_spots
        SET status = 'occupied', employee_id = %s
        WHERE id = %s
        """,
        (member["employee_id"], spot["id"]),
    )
    cursor.execute(
        "UPDATE waitlist_entries SET status = 'awarded' WHERE id = %s",
        (member["id"],),
    )
    return {"spot_code": spot["spot_code"], "waitlist_entry_id": member["id"]}
