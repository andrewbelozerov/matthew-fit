CREATE TABLE users(id TEXT PRIMARY KEY, role TEXT NOT NULL CHECK(role IN ('developer','editor','adult','child')));
CREATE TABLE profiles(id TEXT PRIMARY KEY, data TEXT NOT NULL CHECK(json_valid(data)), rev INTEGER NOT NULL DEFAULT 1);
CREATE TABLE grants(user_id TEXT NOT NULL REFERENCES users(id), profile_id TEXT NOT NULL REFERENCES profiles(id), can_write INTEGER NOT NULL CHECK(can_write IN(0,1)), PRIMARY KEY(user_id,profile_id));
CREATE TABLE invites(hash TEXT PRIMARY KEY,user_id TEXT NOT NULL REFERENCES users(id),expires INTEGER NOT NULL,consumed INTEGER NOT NULL DEFAULT 0 CHECK(consumed IN(0,1)));
CREATE TABLE sessions(hash TEXT PRIMARY KEY,user_id TEXT NOT NULL REFERENCES users(id),expires INTEGER NOT NULL,revoked INTEGER NOT NULL DEFAULT 0 CHECK(revoked IN(0,1)));
CREATE INDEX sessions_user ON sessions(user_id);