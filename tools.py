# importing the json library to load the json
import json;

# importing path for load the json file (notes.json) using Path and file system
from pathlib import Path;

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
    """Searching data from the notes based on query"""

    # load the notes into notes variable
    notes=  load_notes();

    # fetching the results based on the query
    results =[
        note for note in notes
        if query.lower() in note["content"].lower()
    ]

    if not results:
        return "No results found"

    return results



    

