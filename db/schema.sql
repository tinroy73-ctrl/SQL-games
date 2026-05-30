PRAGMA foreign_keys = ON;

CREATE TABLE characters (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  race TEXT NOT NULL,
  role TEXT NOT NULL,
  location TEXT NOT NULL,
  allegiance TEXT NOT NULL
);

CREATE TABLE locations (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  region TEXT NOT NULL,
  description TEXT NOT NULL
);

CREATE TABLE items (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  type TEXT NOT NULL,
  owner_id INTEGER,
  origin TEXT,
  FOREIGN KEY(owner_id) REFERENCES characters(id)
);

CREATE TABLE rings (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  power TEXT NOT NULL,
  owner_id INTEGER,
  location_id INTEGER,
  FOREIGN KEY(owner_id) REFERENCES characters(id),
  FOREIGN KEY(location_id) REFERENCES locations(id)
);

CREATE TABLE journeys (
  id INTEGER PRIMARY KEY,
  character_id INTEGER NOT NULL,
  location TEXT NOT NULL,
  step INTEGER NOT NULL,
  notes TEXT,
  FOREIGN KEY(character_id) REFERENCES characters(id)
);
