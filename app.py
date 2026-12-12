import gradio as gr

from engine import ask, build_index

DISCLAIMER = "Information only, not legal or medical advice. Use public documents only."


def friendly(err):
    text = str(err)
    low = text.lower()
    if "429" in text or "rate" in low or "quota" in low or "resource_exhausted" in low:
        return "The free API limit was reached. Please wait a minute and try again."
    if "401" in text or "api key" in low or "unauthorized" in low:
        return "The API key is missing or not valid. Check the .env file."
    return text


def upload(file):
    """Returns (status message, index or None)."""
    if file is None:
        return "No file.", None
    path = file if isinstance(file, str) else file.name
    if not path.lower().endswith(".pdf"):
        return "Please upload a PDF file.", None
    try:
        index = build_index(path)
    except Exception as err:
        return f"Could not read the PDF: {friendly(err)}", None
    return "Ready. Ask a question about the document.", index


def chat(question, index):
    if not question or not question.strip():
        return "Please type a question."
    try:
        text, sources = ask(index, question.strip()[:2000])
    except Exception as err:
        return f"Something went wrong: {friendly(err)}"
    if not sources:
        return text
    cites = "\n".join(f"- {name}, page {page}" for name, page in sources)
    return f"{text}\n\nSources:\n{cites}"


with gr.Blocks(title="Document Assistant") as demo:
    gr.Markdown(f"# Document Assistant\n{DISCLAIMER} Max 100 pages. "
                "Text is sent to Gemini and Groq, so do not upload private files.")
    index_state = gr.State(None)   # one index per visitor session
    pdf = gr.File(label="Upload a PDF", file_types=[".pdf"])
    status = gr.Textbox(label="Status")
    pdf.change(upload, pdf, [status, index_state])
    question = gr.Textbox(label="Question")
    reply = gr.Textbox(label="Answer", lines=10)
    question.submit(chat, [question, index_state], reply)

if __name__ == "__main__":
    demo.launch()
