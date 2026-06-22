"""
Chat Search Tool
Query the SQLite database to search chats by keywords, topic, and tags.
Educational tool to learn SQL!
"""

import sqlite3
from pathlib import Path
from datetime import datetime

# Database path
SCRIPT_DIR = Path(__file__).parent
DATABASE_DIR = SCRIPT_DIR.parent / "database"
DB_PATH = DATABASE_DIR / "chats.db"


def search_by_keyword(keyword):
    """
    Search chats by keyword using SQL LIKE query.
    This is a basic SQL search example.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print(f"\n🔍 Searching for: '{keyword}'")
    print("=" * 70)
    
    # SQL Query with LIKE wildcard
    cursor.execute('''
        SELECT id, title, topic, tags, created_at, word_count
        FROM chats
        WHERE title LIKE ? OR topic LIKE ? OR tags LIKE ? OR content_preview LIKE ?
        ORDER BY created_at DESC
    ''', (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
    
    results = cursor.fetchall()
    conn.close()
    
    if results:
        print(f"Found {len(results)} result(s):\n")
        for chat_id, title, topic, tags, created_at, word_count in results:
            print(f"ID: {chat_id}")
            print(f"Title: {title}")
            print(f"Topic: {topic}")
            print(f"Tags: {tags}")
            print(f"Created: {created_at}")
            print(f"Words: {word_count}")
            print("-" * 70)
    else:
        print("No results found.")
    
    return results


def search_by_topic(topic):
    """Search chats by topic."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print(f"\n📚 Chats in topic: '{topic}'")
    print("=" * 70)
    
    cursor.execute('''
        SELECT id, title, topic, tags, created_at, word_count
        FROM chats
        WHERE topic LIKE ?
        ORDER BY created_at DESC
    ''', (f'%{topic}%',))
    
    results = cursor.fetchall()
    conn.close()
    
    if results:
        print(f"Found {len(results)} result(s):\n")
        for chat_id, title, topic, tags, created_at, word_count in results:
            print(f"[{chat_id}] {title[:50]}")
            print(f"    Topic: {topic} | Created: {created_at}")
            print()
    else:
        print("No results found.")
    
    return results


def show_all_chats():
    """Display all archived chats."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n📖 All Archived Chats")
    print("=" * 70)
    
    cursor.execute('''
        SELECT id, title, topic, created_at, word_count
        FROM chats
        ORDER BY created_at DESC
    ''')
    
    results = cursor.fetchall()
    conn.close()
    
    if results:
        print(f"Total: {len(results)} chat(s)\n")
        for chat_id, title, topic, created_at, word_count in results:
            print(f"[{chat_id:3d}] {title[:50]:<50} | {topic}")
            print(f"       {created_at} | {word_count} words")
            print()
    else:
        print("No chats archived yet.")
    
    return results


def show_statistics():
    """Show database statistics."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("\n📊 Archive Statistics")
    print("=" * 70)
    
    # Total chats
    cursor.execute('SELECT COUNT(*) FROM chats')
    total_chats = cursor.fetchone()[0]
    
    # Total words
    cursor.execute('SELECT SUM(word_count) FROM chats')
    total_words = cursor.fetchone()[0] or 0
    
    # Topics breakdown
    cursor.execute('''
        SELECT topic, COUNT(*) as count
        FROM chats
        GROUP BY topic
        ORDER BY count DESC
    ''')
    topics = cursor.fetchall()
    
    # Most recent
    cursor.execute('''
        SELECT title, created_at FROM chats
        ORDER BY created_at DESC LIMIT 3
    ''')
    recent = cursor.fetchall()
    
    conn.close()
    
    print(f"Total Chats: {total_chats}")
    print(f"Total Words: {total_words:,}")
    print(f"\nTop Topics:")
    for topic, count in topics[:5]:
        print(f"  • {topic}: {count} chat(s)")
    
    print(f"\nRecent Chats:")
    for title, created_at in recent:
        print(f"  • {title[:50]} ({created_at})")
    
    print()


def interactive_search():
    """Interactive search mode."""
    print("\n" + "=" * 70)
    print("CHAT ARCHIVE SEARCH - Interactive Mode")
    print("=" * 70)
    print("\nCommands:")
    print("  'search <keyword>' - Search by keyword")
    print("  'topic <topic>'    - Search by topic")
    print("  'list'             - Show all chats")
    print("  'stats'            - Show statistics")
    print("  'quit'             - Exit")
    print("\n")
    
    while True:
        try:
            cmd = input(">>> ").strip().lower()
            
            if cmd == 'quit':
                print("Goodbye!")
                break
            elif cmd == 'list':
                show_all_chats()
            elif cmd == 'stats':
                show_statistics()
            elif cmd.startswith('search '):
                keyword = cmd.replace('search ', '').strip()
                search_by_keyword(keyword)
            elif cmd.startswith('topic '):
                topic = cmd.replace('topic ', '').strip()
                search_by_topic(topic)
            else:
                print("Unknown command. Try 'search', 'topic', 'list', 'stats', or 'quit'")
        
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    # Run in interactive mode
    interactive_search()
    
    # Or uncomment below for batch operations:
    # show_all_chats()
    # show_statistics()
    # search_by_keyword("Python")
    # search_by_topic("Learning")
