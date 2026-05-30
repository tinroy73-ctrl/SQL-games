INSERT INTO characters (name, race, role, location, allegiance) VALUES
('Frodo', 'Hobbit', 'Ring-bearer', 'Shire', 'Fellowship'),
('Sam', 'Hobbit', 'Gardener', 'Shire', 'Fellowship'),
('Gandalf', 'Maiar', 'Wizard', 'Rivendell', 'Fellowship'),
('Aragorn', 'Human', 'Ranger', 'Rivendell', 'Fellowship'),
('Legolas', 'Elf', 'Archer', 'Lothlorien', 'Fellowship'),
('Gimli', 'Dwarf', 'Warrior', 'Lothlorien', 'Fellowship'),
('Boromir', 'Human', 'Warrior', 'Rivendell', 'Fellowship'),
('Merry', 'Hobbit', 'Scout', 'Rivendell', 'Fellowship'),
('Pippin', 'Hobbit', 'Scout', 'Rivendell', 'Fellowship'),
('Sauron', 'Maia', 'Dark Lord', 'Mordor', 'Enemy'),
('Gollum', 'Hobbit', 'Stalker', 'Mordor', 'Enemy');

INSERT INTO locations (name, region, description) VALUES
('Shire', 'Eriador', 'The peaceful home of the Hobbits.'),
('Rivendell', 'Eriador', 'The hidden refuge of Elrond.'),
('Moria', 'Mirkwood', 'The ancient dwarven halls.'),
('Lothlorien', 'Rhovanion', 'The realm of the Elves.'),
('Mordor', 'Isthann', 'The land of shadow where the Dark Lord rules.'),
('Mount Doom', 'Mordor', 'The only place the Ring can be unmade.');

INSERT INTO items (name, type, owner_id, origin) VALUES
('One Ring', 'Ring', 1, 'Mount Doom'),
('Sting', 'Sword', 2, 'Rivendell'),
('Anduril', 'Sword', 4, 'Narsil'),
('Phial of Galadriel', 'Gift', 3, 'Lothlorien');

INSERT INTO rings (name, power, owner_id, location_id) VALUES
('One Ring', 'Control and corruption', 1, 5),
('Narya', 'Inspiration', 3, 2);

INSERT INTO journeys (character_id, location, step, notes) VALUES
(1, 'Shire', 1, 'The journey begins in the quiet hills.'),
(1, 'Rivendell', 2, 'Council of Elrond sets the path.'),
(1, 'Moria', 3, 'The mines are dark and dangerous.'),
(1, 'Lothlorien', 4, 'Rest beneath the golden mallorn trees.'),
(1, 'Mordor', 5, 'The land of shadow awaits.'),
(1, 'Mount Doom', 6, 'Only fire can end the ring.');
