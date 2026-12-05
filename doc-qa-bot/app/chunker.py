import re

def chunk_document(text: str, chunk_size: int = 400, overlap: int = 50) -> list[str]:
    """Split document into chunks, trying to respect paragraph boundaries."""
    # Clean the text
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)

    # Split by paragraphs first
    paragraphs = text.split("\n\n")

    chunks = []
    current_chunk = []
    current_length = 0

    for para in paragraphs:
        para_words = para.split()
        para_length = len(para_words)

        if current_length + para_length <= chunk_size:
            current_chunk.append(para)
            current_length += para_length
        else:
            # Save current chunk
            if current_chunk:
                chunks.append("\n\n".join(current_chunk))

            # Start new chunk with overlap from the previous chunk
            if chunks and overlap > 0:
                prev_words = chunks[-1].split()[-overlap:]
                current_chunk = [" ".join(prev_words), para]
                current_length = overlap + para_length
            else:
                current_chunk = [para]
                current_length = para_length

    # Don't forget the last chunk
    if current_chunk:
        chunks.append("\n\n".join(current_chunk))

    return chunks