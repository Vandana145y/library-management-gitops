
import requests
from django.shortcuts import render, get_object_or_404
from django.contrib import messages
from books.models import Book


def summarize_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    extracted_text = book.extracted_text or ""

    if not extracted_text.strip():
        messages.error(request, "No extracted PDF text available for this book.")
        return render(request, "ai_services/summary.html", {
            "book": book,
            "summary": None,
        })

    summary = None

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3.2:3b",
                "prompt": (
                    "Summarize the following book content clearly "
                    "using important points:\n\n" + extracted_text
                ),
                "stream": False,
            },
            timeout=180,
        )

        response.raise_for_status()
        summary = response.json().get("response", "").strip()

    except requests.RequestException as e:
        messages.error(request, f"Unable to connect to Ollama: {e}")

    return render(request, "ai_services/summary.html", {
        "book": book,
        "summary": summary,
    })
