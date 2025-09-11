
import json
import pprint
import os
import requests
# Function to download dump.json from CouchDB with authentication
# Helper to build CouchDB URL from parts
def build_couchdb_url(base_url, db, options):
    """
    Returns a full CouchDB URL from base_url (with port), db name, and options string (e.g. '_all_docs?include_docs=true').
    """
    if not base_url.endswith('/'):
        base_url += '/'
    return f"{base_url}{db}/{options.lstrip('/')}"
def download_dump_json(base_url, db, username, password, out_path="dump.json"):
    """
    Downloads the CouchDB _all_docs?include_docs=true JSON to out_path using HTTP basic auth.
    """
    options = "_all_docs?include_docs=true"
    url = build_couchdb_url(base_url, db, options)
    response = requests.get(url, auth=(username, password), verify=True)
    response.raise_for_status()
    with open(out_path, "wb") as f:
        f.write(response.content)
    print(f"Downloaded {out_path} from {url}")
import time

def parse_json_data(json_path):
    """
    Reads a CouchDB-style dump.json and returns the loaded JSON data.
    """
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return data

def get_plain_type_objects(data):
    """
    Returns a list of 'doc' objects from the loaded JSON data where type == 'plain'.
    """
    plain_docs = []
    for row in data.get('rows', []):
        doc = row.get('doc', {})
        if doc.get('type') == 'plain':
            plain_docs.append(doc)
    return plain_docs

def construct_file(header, doc_lookup):
    childrenIDs = header.get('children', [])
    output = ""
    for id in childrenIDs:
        child_doc = doc_lookup.get(id)
        if child_doc and 'data' in child_doc:
            output += child_doc['data'] + '\n'
    return output

if __name__ == "__main__":
    start_time = time.time()

    #create dump file
    download_dump_json(r'https://127.0.0.1:6984', "coki", "admin", "Learn0319")

    # Make sure "dump.json" exists in the same directory or provide the correct path
    data = parse_json_data("dump.json")
    # Build a lookup of all docs by _id
    all_docs = {}
    for row in data.get('rows', []):
        doc = row.get('doc', {})
        if '_id' in doc:
            all_docs[doc['_id']] = doc

    fileHeaders = [doc for doc in all_docs.values() if doc.get('type') == 'plain']

    for header in fileHeaders:
        if header["_id"].endswith(".md"):
            output = construct_file(header, all_docs)
            # Write to 'notes' subfolder, preserving any subdirectories
            out_path = os.path.join('allNotes', header["_id"])
            dir_name = os.path.dirname(out_path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(output)
    elapsed = time.time() - start_time
    print(f"Done in {elapsed:.3f} seconds.")
