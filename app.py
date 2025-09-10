from flask import Flask, render_template, abort, url_for, request
import markdown
import os
import re


app = Flask(__name__)

# Helper to convert [[file]] to HTML links
def convert_obsidian_links(md_text):
    def repl(match):
        inner = match.group(1)
        if '|' in inner:
            file, label = inner.split('|', 1)
            return f'<a href="/md/{file.strip()}">{label.strip()}</a>'
        return f'<a href="/md/{inner.strip()}">{inner.strip()}</a>'
    return re.sub(r'\[\[([^\]]+)\]\]', repl, md_text)

# Remove YAML front matter if present
def remove_yaml_front_matter(text):
    lines = text.splitlines()
    if lines and lines[0].strip() == '---':
        for i, line in enumerate(lines[1:], 1):
            if line.strip() == '---':
                return '\n'.join(lines[i+1:])
        return ''
    return text

# Extract snippet for search results
def extract_snippet(content):
    lines = content.splitlines()
    nonempty = [l.strip() for l in lines if l.strip()]
    if not nonempty:
        return ''
    # If first non-empty line is not a heading, use it
    if not nonempty[0].startswith('#'):
        return nonempty[0]
    # Otherwise, use first non-heading non-empty line
    for l in nonempty[1:]:
        if not l.startswith('#'):
            return l
    return nonempty[0]  # fallback

@app.route('/')

def index():
    return show_markdown('Index')

@app.route('/md/<name>')

def show_markdown(name):
    notes_dir = os.path.join(os.path.dirname(__file__), 'notes')
    found_path = None
    name_lower = name.lower()
    for root, dirs, files in os.walk(notes_dir):
        for file in files:
            if file.lower().endswith('.md'):
                file_no_ext = os.path.splitext(file)[0].lower()
                if file_no_ext == name_lower:
                    found_path = os.path.join(root, file)
                    break
        if found_path:
            break
    if not found_path:
        return render_template("not_found.html", name=name)
    with open(found_path, 'r', encoding='utf-8') as f:
        md_content = f.read()
    md_content = remove_yaml_front_matter(md_content)
    md_content = re.sub(r'#\w+', '', md_content)
    md_content = convert_obsidian_links(md_content)
    html_content = markdown.markdown(md_content)
    headings = re.findall(r'<h([1-6])>(.*?)</h\1>', html_content)
    outline = []
    for level, text in headings:
        anchor = re.sub(r'\s+', '-', re.sub(r'[^\w\s-]', '', text)).lower()
        text = re.sub(r'<(.*?)>', '', text)
        outline.append({'level': int(level), 'text': text, 'anchor': anchor})
    def add_anchors(match):
        level, text = match.group(1), match.group(2)
        anchor = re.sub(r'\s+', '-', re.sub(r'[^\w\s-]', '', text)).lower()
        return f'<h{level} id="{anchor}">{text}</h{level}>'
    html_content = re.sub(r'<h([1-6])>(.*?)</h\1>', add_anchors, html_content)
    return render_template("wiki_page.html", content=html_content, title=name, outline=outline)

@app.route('/search')

def search():
    query = request.args.get('q', '').strip()
    results = []
    seen = set()
    filename_matches, title_matches, content_matches = [], [], []
    if query:
        notes_dir = os.path.join(os.path.dirname(__file__), 'notes')
        for root, dirs, files in os.walk(notes_dir):
            for file in files:
                if file.lower().endswith('.md'):
                    file_path = os.path.join(root, file)
                    file_no_ext = os.path.splitext(file)[0]
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = remove_yaml_front_matter(f.read())
                    # Title: first non-empty line, or filename
                    title = file_no_ext
                    for line in content.splitlines():
                        if line.strip():
                            title = line.strip().lstrip('#').strip()
                            break
                    # Filename match
                    if query.lower() in file_no_ext.lower() and file_path not in seen:
                        snippet = extract_snippet(content)
                        filename_matches.append({'name': file_no_ext, 'title': title, 'snippet': snippet})
                        seen.add(file_path)
                    # Title match
                    elif query.lower() in title.lower() and file_path not in seen:
                        snippet = extract_snippet(content)
                        title_matches.append({'name': file_no_ext, 'title': title, 'snippet': snippet})
                        seen.add(file_path)
                    # Content match
                    elif query.lower() in content.lower() and file_path not in seen:
                        idx = content.lower().find(query.lower())
                        snippet = ''
                        if idx != -1:
                            start = max(0, idx-40)
                            end = min(len(content), idx+40)
                            snippet = content[start:end].replace('\n', ' ')
                            snippet = snippet.replace(query, f'<b>{query}</b>')
                        content_matches.append({'name': file_no_ext, 'title': title, 'snippet': snippet})
                        seen.add(file_path)
    results = filename_matches + title_matches + content_matches
    return render_template('search_results.html', query=query, results=results)

if __name__ == '__main__':
    app.run(debug=True)
