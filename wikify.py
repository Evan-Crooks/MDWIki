import os
import shutil

#Parse through an obsidian vault and copy notes with the property #Wiki
def has_wiki_property(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        # Check for #Wiki anywhere
        if any('#Wiki' in line for line in lines):
            return True
        # Check for Wiki in YAML frontmatter
        if lines and lines[0].strip() == '---':
            for line in lines[1:]:
                if line.strip() == '---':
                    break
                if 'Wiki' in line:
                    return True
    return False

def copy_wiki_notes(src_folder, dest_folder):
    if not os.path.exists(dest_folder):
        os.makedirs(dest_folder)
    for root, _, files in os.walk(src_folder):
        for file in files:
            if file.endswith('.md'):
                full_path = os.path.join(root, file)
                if has_wiki_property(full_path):
                    rel_path = os.path.relpath(full_path, src_folder)
                    dest_path = os.path.join(dest_folder, rel_path)
                    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                    shutil.copy2(full_path, dest_path)


if __name__ == "__main__":
    target_location = "notes"
    vault_location = r'C:\Users\ecroo\OneDrive\Documents\Obsidian\Crisis on the Kaldean Isles\COKI'
    if os.path.exists(target_location):
        shutil.rmtree(target_location)
    copy_wiki_notes(vault_location, target_location)
# Example usage:
# copy_wiki_notes('path/to/vault', 'path/to/destination')