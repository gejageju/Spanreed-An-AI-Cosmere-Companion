def build_context(retrieved):
    context_parts = ["RELEVANT EVENTS:"]

    for event in retrieved["events"]:
        context_parts.append(
            f"""
Event ID: {event['event_id']}
Reading position: {event['pos']}
Summary: {event['summary']}
"""
        )

    context_parts.append("\nRELEVANT CHAPTER TEXT:")

    for chunk in retrieved["chunks"]:
        context_parts.append(
            f"""
Event ID: {chunk['event_id']}
Reading position: {chunk['pos']}
Text:
{chunk['text']}
"""
        )

    context_parts.append("\nCHARACTER NOTES:")

    for note in retrieved["character_notes"]:
        context_parts.append(
            f"""
Character: {note['character']}
Reading position: {note['pos']}
Note: {note['note']}
"""
        )

    return "\n".join(context_parts)