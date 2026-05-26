import os
import pickle
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

# If modifying these scopes, delete the file token.pickle.
SCOPES = ['https://www.googleapis.com/auth/drive']

# Get the directory where this script is located
SCRIPT_DIR = Path(__file__).parent

def find_credentials():
    """Locate a credentials JSON file.

    Search order:
    1. `GOOGLE_APPLICATION_CREDENTIALS` or `GOOGLE_CREDS` env var
    2. `credentials.json` in the script directory
    3. Common filename patterns up through parent directories
    Returns a Path or None.
    """
    # 1) Environment variable
    env_path = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS') or os.environ.get('GOOGLE_CREDS')
    if env_path:
        p = Path(env_path)
        if p.exists():
            return p

    # 2) Common filenames in script dir and parents
    patterns = [
        'credentials.json',
        'credentials.json.json',
        '*client_secret*.json',
        '*credentials*.json'
    ]

    for base in [SCRIPT_DIR] + list(SCRIPT_DIR.parents):
        for pat in patterns:
            for f in base.glob(pat):
                if f.is_file():
                    return f

    return None


def get_service():
    creds = None
    token_file = SCRIPT_DIR / 'token.pickle'
    creds_file = find_credentials()

    if not creds_file:
        raise FileNotFoundError(
            f"OAuth credentials file not found. Please place a credentials JSON (e.g. credentials.json) in {SCRIPT_DIR} "
            "or set the environment variable GOOGLE_APPLICATION_CREDENTIALS to its path."
        )

    # Load existing credentials if present
    if token_file.exists():
        with open(token_file, 'rb') as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            print(f"Using credentials file: {creds_file}")
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_file), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_file, 'wb') as token:
            pickle.dump(creds, token)
    return build('drive', 'v3', credentials=creds)

def get_or_create_folder(service, folder_name, parent_id='root'):
    """Finds a folder by name or creates it if it doesn't exist."""
    query = f"name = '{folder_name}' and mimeType = 'application/vnd.google-apps.folder' and '{parent_id}' in parents and trashed = false"
    results = service.files().list(q=query, fields="files(id)").execute()
    items = results.get('files', [])
    if items:
        return items[0]['id']
    
    file_metadata = {
        'name': folder_name,
        'mimeType': 'application/vnd.google-apps.folder',
        'parents': [parent_id]
    }
    folder = service.files().create(body=file_metadata, fields='id').execute()
    return folder.get('id')

def ensure_path(service, path):
    """Ensures a nested folder path exists (e.g., 'Media/Photos/2024') and returns the final ID."""
    parent_id = 'root'
    for part in path.split('/'):
        parent_id = get_or_create_folder(service, part, parent_id)
    return parent_id

def move_file(service, file_id, new_parent_id):
    """Moves a file to a new folder by updating its parents."""
    file = service.files().get(fileId=file_id, fields='parents').execute()
    previous_parents = ",".join(file.get('parents', []))
    service.files().update(fileId=file_id, addParents=new_parent_id, removeParents=previous_parents, fields='id, parents').execute()

def determine_category(item):
    """Determines the folder path based on filename keywords and metadata."""
    name = item.get('name', '').lower()
    mime = item.get('mimeType', '')
    
    # 1. Organize Photos/Videos by Year
    if 'image' in mime or 'video' in mime:
        # Try to get year from metadata
        metadata = item.get('imageMediaMetadata', {})
        time = metadata.get('time', '')
        year = time[:4] if time else "Unsorted"
        return f"Media/By Year/{year}"

    # 2. Categorize Documents by Content Keywords
    content_map = {
        'Travel': ['trip', 'vacation', 'flight', 'hotel', 'booking', 'passport', 'travel'],
        'Finances': ['invoice', 'receipt', 'tax', 'bill', 'bank', 'statement', 'finance'],
        'Work': ['project', 'client', 'meeting', 'contract', 'proposal', 'resume'],
        'Learning': ['course', 'certificate', 'book', 'tutorial', 'study', 'exam']
    }

    for category, keywords in content_map.items():
        if any(word in name for word in keywords):
            return f"Personal/{category}"

    return "Inbox/Uncategorized"

def organize_drive():
    service = get_service()

    # List only files in the root directory to avoid moving files already in folders
    results = service.files().list(
        pageSize=100, 
        fields="nextPageToken, files(id, name, mimeType, imageMediaMetadata)",
        q="'root' in parents and mimeType != 'application/vnd.google-apps.folder' and trashed = false"
    ).execute()
    items = results.get('files', [])

    if not items:
        print('No unsorted files found in root.')
        return

    for item in items:
        target_path = determine_category(item)
        print(f"Moving '{item['name']}' to '{target_path}'...")
        
        target_folder_id = ensure_path(service, target_path)
        move_file(service, item['id'], target_folder_id)

if __name__ == '__main__':
    organize_drive()
