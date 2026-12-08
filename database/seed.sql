INSERT INTO resources (id, name, kind, location, description, requires_approval) VALUES
    (1, 'Systems Lab A', 'Lab', 'Engineering Block · 201', '24 seats', false),
    (2, 'Innovation Lab', 'Lab', 'Engineering Block · 204', '16 seats', true),
    (3, 'Epson Projector', 'Projector', 'Media Desk', 'HDMI and USB-C', false),
    (4, 'Portable Projector', 'Projector', 'Media Desk', 'HDMI input', false),
    (5, 'Audio Kit', 'Equipment', 'Media Desk', 'Two microphones', false),
    (6, 'Robotics Kit', 'Equipment', 'Engineering Store', 'Controller and sensors', true)
ON CONFLICT (id) DO NOTHING;

INSERT INTO notices (title, body) VALUES
    ('Booking hours', 'Book campus resources in one-hour slots from 9 am to 5 pm.'),
    ('Equipment pickup', 'Collect confirmed equipment from the listed desk at the start of your slot.')
ON CONFLICT (title) DO NOTHING;
