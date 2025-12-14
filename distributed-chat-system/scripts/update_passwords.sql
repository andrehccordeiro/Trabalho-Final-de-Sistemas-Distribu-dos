-- Update user passwords with correct bcrypt hashes
UPDATE users SET password_hash = '$2b$12$fK8xnhWL01.HDCxk2X0xRuDYj7Zakrbbng01rZe.O3OLaqiZXanOy' WHERE username = 'alice';
UPDATE users SET password_hash = '$2b$12$45CIU8lqO7m453N7RT1i8ulWh2NlSUEnhNsaZ9Cr65dD5Rthe3Eua' WHERE username = 'bob';
UPDATE users SET password_hash = '$2b$12$k29OFOCTWvp1KEYM6r7iiOFOS8Iz6p4xaPpqU0oot2UF4m.UQiR/O' WHERE username = 'carol';

