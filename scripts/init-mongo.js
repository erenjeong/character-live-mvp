// MongoDB initialization script
// This script runs when MongoDB container starts for the first time

// Switch to the character_live_mvp database
db = db.getSiblingDB('character_live_mvp');

// Create a user for the application
db.createUser({
  user: 'app_user',
  pwd: 'app_password',
  roles: [
    {
      role: 'readWrite',
      db: 'character_live_mvp'
    }
  ]
});

// Create initial collections
db.createCollection('users');
db.createCollection('tasks');
db.createCollection('contexts');
db.createCollection('github_events');
db.createCollection('linear_issues');

// Create indexes
db.users.createIndex({ email: 1 }, { unique: true });
db.tasks.createIndex({ created_at: -1 });
db.tasks.createIndex({ status: 1, priority: -1 });
db.contexts.createIndex({ workspace_id: 1, created_at: -1 });
db.github_events.createIndex({ created_at: -1 });
db.linear_issues.createIndex({ identifier: 1 }, { unique: true });

print('MongoDB initialization completed.');