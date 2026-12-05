# importing the json library to load the json
import json;

# importing path for load the json file (notes.json) using Path and file system
from pathlib import Path;

import re

# creating file object
NOTES_FILE = Path(__file__).with_name("notes.json");

def load_notes():
    """Load previously saved notes."""

    if not NOTES_FILE.exists():
        return []

    with open(NOTES_FILE, "r", encoding="utf-8") as file:

        content = file.read().strip()

        # Handle empty files
        if not content:
            return []

        try:
            notes = json.loads(content)

        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid JSON file: {NOTES_FILE}"
            ) from error

        if not isinstance(notes, list):
            raise ValueError("Notes must be stored as a JSON list.")

        return notes

def add_note(content: str):
    """Save Information into the knowledge Base"""

    # loading the notes into notes variable
    notes =  load_notes();

    # generationg the id based on notes
    next_id = max(
        (note["id"] for note in notes),
        default = 0
    ) + 1

    # creating the note variable with data 
    note = {
        "id" : next_id,
        "content": content
    }

    # Adding the note to notes variable
    notes.append(note)

    # writing the data to the file
    with open(NOTES_FILE, "w", encoding="utf-8") as file:
        json.dump(notes, file, indent= 4)

    return f"Note saved successfully. ID: {next_id}"

def search_notes(query:str):
    """Search information in the knowledge base"""

    # Validate LLM-generated arguments
    if isinstance(query, dict):
        query = (
            query.get("query") 
            or query.get("keyword")
            or query.get("term")
        )

    if not isinstance(query, str) or not query.strip():
        return "Invalid search query. Please provide a keyword"
    
    # load the notes into notes variable
    notes =  load_notes();

    query_words = normalize_words(query)

    if not query_words:
        return "Please provide a search keyword"

    results = []

    for note in notes: 
        note_words = normalize_words(note["content"])

        if query_words.issubset(note_words):
            results.append(note)


    if not results:
        return "No Matching notes found."
    
    return results;

def normalize_words(text:str):
    words =  re.findall(r"[a-z0-9]+", text.lower())

    normalized = set();

    for word in words:

        if len(word) > 4 and word.endswith("ies"):
            word = word[:-3] + "y"

        elif len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]

        normalized.add(word)

    return normalized

    

