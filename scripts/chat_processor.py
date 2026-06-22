"""
Chat Archive Processor
Monitors raw_chats folder and processes chat transcripts into organized archives
with SQLite database for searchability.
"""

import os
import sqlite3
from datetime import datetime
import re
from pathlib import Path

# Folder paths
SCRIPT_DIR = Path(__file__).parent
ARCHIVE_DIR = SCRIPT_DIR.parent
RAW_CHATS_DIR = ARCHIVE_DIR / "raw_chats"
PROCESSED_CHATS_DIR = ARCHIVE_DIR / "processed_chats"
DATABASE_DIR = ARCHIVE_DIR / "database"
DB_PATH = DATABASE_DIR / "chats.db"


def init_database():
    """Initialize SQLite database with schema."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create main chats table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT UNIQUE NOT NULL,
            title TEXT,
            topic TEXT,
            tags TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            processed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            content_preview TEXT,
            file_path TEXT,
            word_count INTEGER
        )
    ''')
    
    # Create search index table for full-text searching
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS keywords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            keyword TEXT,
            frequency INTEGER DEFAULT 1,
            FOREIGN KEY(chat_id) REFERENCES chats(id),
            UNIQUE(chat_id, keyword)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✓ Database initialized")


def extract_metadata_from_chat(content):
    """
    Extract topic/keywords and create preview from chat content.
    Returns: (title, topic, tags, preview, word_count)
    """
    lines = content.split('\n')
    
    # Try to create a title from first meaningful line
    title = "Untitled Chat"
    for line in lines[:10]:
        if line.strip() and len(line.strip()) > 10:
            title = line.strip()[:100]  # First 100 chars
            break
    
    # Auto-detect topics from keywords
    topic_keywords = {
        'Python': r'\bpython\b|\bpy\b|\.py\b',
        'GitHub': r'\bgithub\b|git\b|repository\b|\.git',
        'Web Development': r'\bhtml\b|\bjs\b|\breact\b|\bnode\.js\b|\bweb\b',
        'Database': r'\bsql\b|\bdatabase\b|\bsqlite\b|\bquery\b',
        'Learning': r'\blearn\b|tutorial\b|guide\b|how\sto\b',
        'Setup': r'\bsetup\b|\binstall\b|\bconfigure\b|\binit\b',
        'Debugging': r'\bdebug\b|\berror\b|\bfix\b|troubleshoot\b',
        'Data Science': r'\bdata\b|\bai\b|\bmachine.learning\b|\banalysis\b',
    }
    
    detected_topics = set()
    content_lower = content.lower()
    
    for topic, pattern in topic_keywords.items():
        if re.search(pattern, content_lower):
            detected_topics.add(topic)
    
    topic = ", ".join(detected_topics) if detected_topics else "General"
    
    # Create preview (first 300 chars)
    preview = ' '.join(lines[:5])[:300]
    
    # Count words
    word_count = len(content.split())
    
    # Extract common terms as tags
    tags = ", ".join(list(detected_topics)[:3])
    
    return title, topic, tags, preview, word_count


def save_processed_chat(filename, content, metadata):
    """Save processed chat as markdown file."""
    title, topic, tags, _, word_count = metadata
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Create markdown file
    md_filename = f"{Path(filename).stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    md_path = PROCESSED_CHATS_DIR / topic.split(',')[0].strip() / md_filename
    
    # Create topic subdirectories
    md_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Write markdown with metadata header
    md_content = f"""# {title}

**Metadata:**
- Topic: {topic}
- Tags: {tags}
- Words: {word_count}
- Created: {timestamp}
- Original File: {filename}

---

## Chat Content

{content}
"""
    
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(md_content)
    
    return str(md_path)


def add_to_database(filename, metadata, file_path):
    """Add chat to SQLite database."""
    title, topic, tags, preview, word_count = metadata
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO chats (filename, title, topic, tags, content_preview, file_path, word_count)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (filename, title, topic, tags, preview, file_path, word_count))
        
        # Get the inserted chat ID
        chat_id = cursor.lastrowid
        
        # Extract keywords for search index
        keywords = set()
        keywords.update(k.strip() for k in topic.split(',') if k.strip())
        keywords.update(k.strip() for k in tags.split(',') if k.strip())
        keywords.update(title.split())
        
        for keyword in keywords:
            keyword = keyword.strip().lower()
            if len(keyword) > 2:  # Only index words longer than 2 chars
                cursor.execute('''
                    INSERT OR IGNORE INTO keywords (chat_id, keyword)
                    VALUES (?, ?)
                ''', (chat_id, keyword))
        
        conn.commit()
        print(f"✓ Added to database: {title}")
        return True
    except sqlite3.IntegrityError:
        print(f"⚠ Already processed: {filename}")
        return False
    finally:
        conn.close()

print("RAW_CHATS_DIR=", RAW_CHATS_DIR)
print("Exists:", RAW_CHATS_DIR.exists())
print("Files:", [p.name for p in RAW_CHATS_DIR.glob('*.*')])

def process_raw_chats():
    """Monitor raw_chats folder and process new files."""
    print("RAW_CHATS_DIR=", RAW_CHATS_DIR)
    print("Exists:", RAW_CHATS_DIR.exists())
    print("Files:", [p.name for p in RAW_CHATS_DIR.glob('*.*')])

    if not RAW_CHATS_DIR.exists():
        print("✗ raw_chats folder not found")
        return
    
    raw_files = list(RAW_CHATS_DIR.glob('*.*'))
    
    if not raw_files:
        print("ℹ No files in raw_chats folder")
        return
    
    processed_count = 0
    
    for file_path in raw_files:
        if file_path.suffix in ['.txt', '.md']:
            print(f"\nProcessing: {file_path.name}")
            
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Extract metadata
                metadata = extract_metadata_from_chat(content)
                
                # Save as organized markdown
                processed_path = save_processed_chat(file_path.name, content, metadata)
                
                # Add to database
                if add_to_database(file_path.name, metadata, processed_path):
                    processed_count += 1
                    # Optionally delete after processing
                    # file_path.unlink()
                    print(f"  → Saved to: {processed_path}")
            
            except Exception as e:
                print(f"✗ Error processing {file_path.name}: {e}")
    
    print(f"\n{'='*50}")
    print(f"Processing complete! {processed_count} new chats added.")


if __name__ == "__main__":
    init_database()
    process_raw_chats()
