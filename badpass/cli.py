"""CLI interface for BadPass password manager."""

import argparse
import os
import sys
import getpass
from pathlib import Path
from badpass import crypto
from badpass import database
from badpass import git_ops
from badpass import utils


# Default database filename
DB_FILENAME = 'passwords.json'


def get_repo_path() -> str:
    """Get the repository path (current working directory)."""
    return os.getcwd()


def get_db_path() -> str:
    """Get the path to the database file."""
    return os.path.join(get_repo_path(), DB_FILENAME)


def cmd_init(args):
    """Initialize or clone repository."""
    repo_path = get_repo_path()
    
    try:
        if args.repo_url:
            print(f"Cloning repository from {args.repo_url}...")
            git_ops.init_repo(args.repo_url, repo_path)
        else:
            print("Initializing new git repository...")
            git_ops.init_repo(None, repo_path)
        
        # Ensure database exists
        db_path = get_db_path()
        utils.ensure_db_exists(db_path)
        
        print(f"Repository initialized at {repo_path}")
        if args.repo_url:
            print("Database file created/loaded.")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_add_user(args):
    """Add a new user to the database."""
    db_path = get_db_path()
    
    try:
        # Ensure database exists
        utils.ensure_db_exists(db_path)
        
        # Load database
        data = database.load_database(db_path)
        
        # Check if user already exists
        if database.get_user(data, args.username):
            print(f"Error: User '{args.username}' already exists", file=sys.stderr)
            sys.exit(1)
        
        # Get user password
        password = getpass.getpass("Enter password for new user: ")
        password_confirm = getpass.getpass("Confirm password: ")
        
        if password != password_confirm:
            print("Error: Passwords do not match", file=sys.stderr)
            sys.exit(1)
        
        if not password:
            print("Error: Password cannot be empty", file=sys.stderr)
            sys.exit(1)
        
        # Check if this is the first user (generate master key) or use existing
        if len(data['users']) == 0:
            # First user - generate master key
            master_key = crypto.generate_master_key()
            print("Generated new master key (first user)")
        else:
            # Get master key from first user (we need one user's password to decrypt it)
            print("To add a new user, we need to decrypt the existing master key.")
            first_user = data['users'][0]
            first_username = first_user['username']
            first_password = getpass.getpass(f"Enter password for existing user '{first_username}': ")
            
            try:
                user_key = crypto.derive_key(first_password)
                encrypted_master_key = first_user['encrypted_master_key']
                master_key = crypto.decrypt_master_key(encrypted_master_key, user_key)
            except ValueError as e:
                print(f"Error: {e}", file=sys.stderr)
                sys.exit(1)
        
        # Encrypt master key with new user's password
        user_key = crypto.derive_key(password)
        encrypted_master_key = crypto.encrypt_master_key(master_key, user_key)
        
        # Add user to database
        database.add_user(data, args.username, encrypted_master_key)
        
        # Save database
        database.save_database(db_path, data)
        
        # Push changes if in git repo
        repo_path = get_repo_path()
        if git_ops.check_repo_status(repo_path):
            try:
                git_ops.push_changes(repo_path, f"Add user: {args.username}")
            except Exception:
                pass  # Ignore push errors
        
        print(f"User '{args.username}' added successfully")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_add_password(args):
    """Add a password entry."""
    db_path = get_db_path()
    
    try:
        # Get user credentials
        username = getpass.getuser()
        username_input = input(f"Username for database access [{username}]: ").strip() or username
        password = getpass.getpass("Password for database access: ")
        
        # Authenticate and get master key
        master_key = utils.get_master_key(username_input, password, db_path)
        
        # Encrypt password
        encrypted_password = crypto.encrypt_password(args.password, master_key)
        
        # Create entry
        entry = {
            'name': args.name,
            'username': args.username_entry,
            'encrypted_password': encrypted_password,
            'notes': args.notes or ''
        }
        
        # Load database
        data = database.load_database(db_path)
        
        # Add entry
        database.add_password_entry(data, entry)
        
        # Save database
        database.save_database(db_path, data)
        
        # Push changes if in git repo
        repo_path = get_repo_path()
        if git_ops.check_repo_status(repo_path):
            try:
                git_ops.push_changes(repo_path, f"Add password: {args.name}")
            except Exception:
                pass  # Ignore push errors
        
        print(f"Password entry '{args.name}' added successfully")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_get_password(args):
    """Get a password entry."""
    db_path = get_db_path()
    
    try:
        # Get user credentials
        username = getpass.getuser()
        username_input = input(f"Username for database access [{username}]: ").strip() or username
        password = getpass.getpass("Password for database access: ")
        
        # Authenticate and get master key
        master_key = utils.get_master_key(username_input, password, db_path)
        
        # Load database
        data = database.load_database(db_path)
        
        # Get entry
        entry = database.get_password_entry(data, args.name)
        if not entry:
            print(f"Error: Password entry '{args.name}' not found", file=sys.stderr)
            sys.exit(1)
        
        # Decrypt password
        decrypted_password = crypto.decrypt_password(entry['encrypted_password'], master_key)
        
        # Display entry
        print(f"\nName: {entry['name']}")
        print(f"Username: {entry['username']}")
        print(f"Password: {decrypted_password}")
        if entry.get('notes'):
            print(f"Notes: {entry['notes']}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_list_passwords(args):
    """List all password entries."""
    db_path = get_db_path()
    
    try:
        # Load database
        data = database.load_database(db_path)
        
        # List entries
        entries = database.list_password_entries(data)
        
        if not entries:
            print("No password entries found.")
        else:
            print("Password entries:")
            for name in entries:
                print(f"  - {name}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_delete_password(args):
    """Delete a password entry."""
    db_path = get_db_path()
    
    try:
        # Get user credentials
        username = getpass.getuser()
        username_input = input(f"Username for database access [{username}]: ").strip() or username
        password = getpass.getpass("Password for database access: ")
        
        # Authenticate (verify user can access)
        utils.get_master_key(username_input, password, db_path)
        
        # Load database
        data = database.load_database(db_path)
        
        # Delete entry
        if not database.delete_password_entry(data, args.name):
            print(f"Error: Password entry '{args.name}' not found", file=sys.stderr)
            sys.exit(1)
        
        # Save database
        database.save_database(db_path, data)
        
        # Push changes if in git repo
        repo_path = get_repo_path()
        if git_ops.check_repo_status(repo_path):
            try:
                git_ops.push_changes(repo_path, f"Delete password: {args.name}")
            except Exception:
                pass  # Ignore push errors
        
        print(f"Password entry '{args.name}' deleted successfully")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def cmd_sync(args):
    """Sync with remote repository."""
    repo_path = get_repo_path()
    
    try:
        if not git_ops.check_repo_status(repo_path):
            print("Error: Not a git repository. Run 'init' first.", file=sys.stderr)
            sys.exit(1)
        
        print("Pulling latest changes...")
        git_ops.pull_changes(repo_path)
        print("Sync completed successfully")
        
    except ValueError as e:
        # User-friendly error message
        error_msg = str(e)
        if "No remote repository configured" in error_msg:
            print(f"Error: {error_msg}", file=sys.stderr)
            print("\nTo set up a remote repository:", file=sys.stderr)
            print("  1. Create a repository on GitHub", file=sys.stderr)
            print("  2. Run: git remote add origin <your-repo-url>", file=sys.stderr)
            print("  3. Run: git push -u origin main", file=sys.stderr)
        else:
            print(f"Error: {error_msg}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='BadPass - A shared password manager using GitHub as backend',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # init command
    init_parser = subparsers.add_parser('init', help='Initialize or clone repository')
    init_parser.add_argument('repo_url', nargs='?', help='GitHub repository URL (optional)')
    init_parser.set_defaults(func=cmd_init)
    
    # add-user command
    add_user_parser = subparsers.add_parser('add-user', help='Add a new user')
    add_user_parser.add_argument('username', help='Username to add')
    add_user_parser.set_defaults(func=cmd_add_user)
    
    # add-password command
    add_pass_parser = subparsers.add_parser('add-password', help='Add a password entry')
    add_pass_parser.add_argument('name', help='Name/identifier for the password entry')
    add_pass_parser.add_argument('username_entry', help='Username for the service')
    add_pass_parser.add_argument('password', help='Password to store')
    add_pass_parser.add_argument('--notes', help='Optional notes')
    add_pass_parser.set_defaults(func=cmd_add_password)
    
    # get-password command
    get_pass_parser = subparsers.add_parser('get-password', help='Get a password entry')
    get_pass_parser.add_argument('name', help='Name of the password entry')
    get_pass_parser.set_defaults(func=cmd_get_password)
    
    # list-passwords command
    list_pass_parser = subparsers.add_parser('list-passwords', help='List all password entries')
    list_pass_parser.set_defaults(func=cmd_list_passwords)
    
    # delete-password command
    del_pass_parser = subparsers.add_parser('delete-password', help='Delete a password entry')
    del_pass_parser.add_argument('name', help='Name of the password entry to delete')
    del_pass_parser.set_defaults(func=cmd_delete_password)
    
    # sync command
    sync_parser = subparsers.add_parser('sync', help='Sync with remote repository')
    sync_parser.set_defaults(func=cmd_sync)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    args.func(args)


if __name__ == '__main__':
    main()

