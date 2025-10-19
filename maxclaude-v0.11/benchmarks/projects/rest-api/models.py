"""Data models for REST API."""


class User:
    """User model."""

    def __init__(self, user_id, name, email):
        self.id = user_id
        self.name = name
        self.email = email

    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email
        }


# In-memory database
users_db = {
    1: {'id': 1, 'name': 'Alice Smith', 'email': 'alice@example.com'},
    2: {'id': 2, 'name': 'Bob Jones', 'email': 'bob@example.com'},
    3: {'id': 3, 'name': 'Charlie Brown', 'email': 'charlie@example.com'},
}
