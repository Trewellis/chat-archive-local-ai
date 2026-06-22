# Chat Archive System

A Python-based system to organize, archive, and search your copilot chat transcripts using SQLite.

## 📁 Folder Structure

```
chat_archive/
├── raw_chats/          # Drop exported chats here
├── processed_chats/    # Auto-organized by topic
├── database/           # SQLite database files
├── scripts/            # Python scripts
│   ├── chat_processor.py
│   └── search_chats.py
└── README.md          # This file
```

## 🚀 Quick Start

### Step 1: Export Your Chat
1. In GitHub Copilot or your chat application, select all the chat text
2. Copy it (`Ctrl+C` or `Cmd+C`)
3. Create a new `.txt` file (e.g., `chat_about_python.txt`)
4. Paste the chat content and save the file

### Step 2: Move to raw_chats Folder
Move or copy your `.txt` file to the `raw_chats/` folder

### Step 3: Run the Processor
Open a terminal in the `scripts/` folder and run:
```bash
python chat_processor.py
```

The script will:
- Read all `.txt` or `.md` files from `raw_chats/`
- Extract topic, keywords, and metadata
- Save organized `.md` files to `processed_chats/` (organized by topic)
- Add entries to the SQLite database
- Create a searchable index

### Step 4: Search Your Chats
Run the search tool:
```bash
python search_chats.py
```

You'll get an interactive prompt to:
- Search by keyword
- Filter by topic
- View all chats
- See statistics

## 📚 Examples

### Search by Keyword
```
>>> search python
```

### Search by Topic
```
>>> topic Learning
```

### View All Chats
```
>>> list
```

### See Statistics
```
>>> stats
```

## 🗄️ Learning SQLite

The system uses SQLite to store and search your chats. Here are some useful SQL queries you can learn from:

### View the Database Schema
```bash
sqlite3 database/chats.db ".schema"
```

### Query Examples
```sql
-- Find all chats about Python
SELECT title, topic, created_at FROM chats WHERE topic LIKE '%Python%';

-- Count chats by topic
SELECT topic, COUNT(*) as chat_count FROM chats GROUP BY topic ORDER BY chat_count DESC;

-- Find chats with most words
SELECT title, word_count FROM chats ORDER BY word_count DESC LIMIT 10;

-- Search for keyword in multiple fields
SELECT title, created_at FROM chats WHERE title LIKE '%GitHub%' OR tags LIKE '%GitHub%';

-- Get chats from last 7 days
SELECT title, created_at FROM chats WHERE created_at > datetime('now', '-7 days');
```

### Using SQLite Command Line
```bash
# Open database
sqlite3 database/chats.db

# Run a query
sqlite> SELECT * FROM chats;

# Get all topics
sqlite> SELECT DISTINCT topic FROM chats;

# Exit
sqlite> .quit
```

## 🏗️ Database Schema

### chats table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PRIMARY KEY | Unique identifier |
| filename | TEXT | Original filename |
| title | TEXT | Chat title (auto-extracted) |
| topic | TEXT | Detected topics |
| tags | TEXT | Comma-separated tags |
| created_at | DATETIME | When added to archive |
| content_preview | TEXT | First 300 chars |
| file_path | TEXT | Path to processed .md file |
| word_count | INTEGER | Number of words |

### keywords table
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER PRIMARY KEY | Unique identifier |
| chat_id | INTEGER | Reference to chats table |
| keyword | TEXT | Search keyword |
| frequency | INTEGER | How many times it appears |

## 💡 Tips

1. **Naming convention**: Name your exported chats descriptively
   - Good: `python_loops_tutorial.txt`
   - Bad: `chat.txt`

2. **Regular backups**: Keep backups of your `raw_chats/` folder

3. **Batch processing**: Drop multiple files in `raw_chats/` and run the processor once

4. **Custom topics**: Edit the `topic_keywords` dictionary in `chat_processor.py` to customize auto-detection

5. **Manual tags**: You can also manually add tags by editing the processed `.md` files

## 🔧 Customization

### Add Custom Topics
Edit `chat_processor.py`, find the `topic_keywords` dictionary, and add new patterns:
```python
topic_keywords = {
    'Your Topic': r'\byour\b|\bkeyword\b',
    ...
}
```

### Adjust Preview Length
Change the preview character limit in `extract_metadata_from_chat()`:
```python
preview = ' '.join(lines[:5])[:500]  # Change 300 to your preference
```

## 🐛 Troubleshooting

**"Database is locked" error**
- Close any other applications accessing the database
- Try restarting the script

**No chats showing**
- Make sure `.txt` files are in `raw_chats/` folder
- Check that files are readable and not empty

**Keywords not detecting your topic**
- Add more keywords to the `topic_keywords` dictionary
- Or manually add tags to the processed `.md` file

## 📖 SQL Learning Resources

- [SQLite Tutorial](https://www.sqlitetutorial.net/)
- [SQL Basics](https://www.w3schools.com/sql/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)

---

Happy archiving! 🎉
