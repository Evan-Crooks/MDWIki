# Flask Markdown Wiki


## Setup Instructions

You can use the Makefile for quick setup and running, or follow the manual steps below.

### Using Makefile (Recommended)

with make installed


```powershell
make full      # Create venv, install requirements, run wikify, and start the app
make install   # Create venv and install requirements
make wikify    # Run wikify.py to populate the notes folder from your vault
make run       # Start the Flask app
make clean     # Remove venv and cache files
```

#### Wikify Usage

- Edit `wikify.py` to define the location of your Obsidian vault (source folder).
- Add the property `Wiki: true` to the YAML front matter of any file in your vault that you want to include in the wiki.
- Run `make wikify` (or `python wikify.py`):
   - This will erase everything in the `notes/` folder and copy over only the selected notes from your vault.
- You can then run the Flask app as usual to browse your wiki.

### Manual Setup

1. **Activate the virtual environment:**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```
3. **Run the Flask app:**
   ```powershell
   python app.py
   ```

The app will be available at [http://127.0.0.1:5000/](http://127.0.0.1:5000/).

---

## Features

- Renders Markdown notes from the `notes/` directory (and all subfolders)
- Obsidian-style links:
   - `[[file]]` links to `file.md`
   - `[[file|label]]` links to `file.md` and displays `label`
- Recursive search:
   - Search bar at the top of every page
   - Results sorted by filename, then title, then content matches
   - Each result shows the filename as a link, with a snippet preview below (even for notes without headings)
- Sidebar outline:
   - Displays a clickable outline of headings for the current note
- Custom CSS:
   - Dark mode and layout via `static/style.css` and `static/things.css`
   - Place your own styles in these files
- YAML front matter is ignored when rendering and searching
- If a page does not exist, a popup alert appears and you remain on the current page

---


## Requirements

- Python 3.8+
- Flask (see requirements.txt)
- markdown (see requirements.txt)

---

## Notes

- Place your Markdown notes in the `notes/` directory (or any subfolder)
- Place your custom CSS in `static/style.css` or `static/things.css`
- The codebase is refactored for maintainability: repeated logic is extracted into helpers
