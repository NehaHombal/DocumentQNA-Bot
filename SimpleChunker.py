def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks."""
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = ' '.join(words[start:end])
        chunks.append(chunk)
        start = end - overlap  # Overlap for context continuity

    return chunks

# Example
# document = "Your very long document text here..."
document = "Modern teams rely on clear, structured communication to stay aligned across different time zones, departments, and shifting priorities, because a concise written update often saves hours of repetitive meetings and prevents costly misunderstandings before they grow into major blockers. When people write with a clear purpose and audience in mind, readers can immediately identify key decisions, open questions, risks, and next steps without digging through endless chat threads or scattered email chains. Good documentation acts like a reliable shared memory for every project, allowing new teammates to understand why a system was designed a certain way, how edge cases were handled, and which trade-offs were accepted along the road. While software tools help organize tasks, track progress, and store knowledge, everyday team habits always matter more than complex features, because even the most advanced workspace becomes noisy and stressful if every minor update is treated like an emergency. Establishing simple agreements around when to send a quick message, when to schedule a live discussion, and when to write a detailed summary protects deep focus and keeps workflows predictable. Testing digital products with real, meaningful sentences reveals far more than scrambled placeholder text ever could, since natural words vary in length, punctuation follows genuine grammatical rhythm, and connected ideas expose how interfaces handle wrapping, truncation, alignment, and scrolling across both compact mobile screens and wide desktop monitors. Search engines, filters, summarization models, and text-processing pipelines also behave more realistically when fed authentic phrasing, varied vocabulary, and natural topic transitions, making it much easier to catch subtle formatting bugs, character-limit issues, and layout overflow early in development. Beyond software testing, clear writing supports better thinking at every stage of a project, because turning vague ideas into plain sentences forces you to verify assumptions, spot missing details, and simplify complicated workflows. Sustainable progress rarely comes from occasional bursts of last-minute effort; instead, it grows out of steady daily routines such as reviewing top priorities each morning, clearing small tasks before they pile up, documenting lessons learned after launches, and protecting uninterrupted blocks of time for focused problem-solving. Over weeks and months, these small improvements in clarity, organization, and consistency compound across teams, reducing friction, speeding up onboarding, and making complex work feel calm, transparent, and manageable for everyone involved. Even when requirements change unexpectedly or deadlines tighten, a team grounded in clear notes, honest status updates, and practical habits can adapt quickly without losing context or repeating past mistakes, turning everyday writing into one of the most durable advantages any organization can build."
chunks = chunk_text(document, chunk_size=100, overlap=30)
print(f"Created {len(chunks)} chunks")