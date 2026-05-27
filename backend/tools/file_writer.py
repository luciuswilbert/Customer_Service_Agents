import os
from pathlib import Path
from langchain.tools import tool

@tool
def write_to_txt(content: str, filename: str) -> str:
    """
    Writes the provided content to a text file inside the backend/output directory.
    
    Args:
        content (str): The textual content to be written to the file.
        filename (str): The name of the file (e.g., 'research_notes.txt').
    """
    try:
        # Resolve backend root and output folder
        backend_dir = Path(__file__).resolve().parent.parent
        output_dir = backend_dir / "output"
        
        # Create the directory if it doesn't exist
        output_dir.mkdir(exist_ok=True, parents=True)
        
        # Ensure valid txt filename
        if not filename.endswith(".txt"):
            filename = f"{filename}.txt"
            
        # Basic safety check: resolve to avoid directory traversal
        safe_filename = Path(filename).name
        file_path = output_dir / safe_filename
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
            
        return f"Successfully wrote content to '{safe_filename}' in the backend/output directory."
    except Exception as e:
        return f"Failed to write text to file. Error: {str(e)}"
