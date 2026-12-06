-- Find crime scene reports for the duck theft on Humphrey Street, July 28, 2025.
SELECT description
FROM crime_scene_reports
WHERE year = 2025
AND month = 7
AND day = 28
AND street = 'Humphrey Street';

-- Find interviews conducted on the day of the theft.
SELECT *
FROM interviews
WHERE year = 2025
AND month = 7
AND day = 28;

-- Find phone calls shorter than one minute on the day of the theft.
SELECT caller, receiver, duration
FROM phone_calls
WHERE year = 2025
AND month = 7
AND day = 28
AND duration < 60;

-- Check the length of Raymond's interview transcript.
SELECT length(transcript)
FROM interviews
WHERE id = 163;

-- Retrieve the remaining part of Raymond's interview transcript.
SELECT substr(transcript, 180, 128) AS remaining_text
FROM interviews
WHERE id = 163;

-- Check the length of Raymond's interview transcript.
SELECT length(transcript)
FROM interviews
WHERE id = 163;

-- Retrieve the remaining part of Raymond's interview transcript.
SELECT substr(transcript, 180, 128) AS remaining_text
FROM interviews
WHERE id = 163;

-- Read the three witness statements related to the bakery theft.
SELECT name, transcript
FROM interviews
WHERE id IN (161, 162, 163);

-- Find vehicles exiting the bakery parking lot within ten minutes of the theft.
SELECT hour, minute, activity, license_plate
FROM bakery_security_logs
WHERE year = 2025
AND month = 7
AND day = 28
AND hour = 10
AND minute BETWEEN 15 AND 25
AND activity = 'exit'
ORDER BY hour, minute;

-- Identify people whose cars exited the bakery parking lot shortly after the theft.
SELECT name, phone_number, license_plate
FROM people
WHERE license_plate IN (
    '5P2BI95',
    '94KL13X',
    '6P58WS2',
    '4328GD8',
    'G412CB7',
    'L93JTIZ',
    '322W7JE',
    '0NTHK55'
);

-- Find withdrawals made at the Leggett Street ATM on the day of the theft.
SELECT account_number, transaction_type, amount
FROM atm_transactions
WHERE year = 2025
AND month = 7
AND day = 28
AND atm_location = 'Leggett Street'
AND transaction_type = 'withdraw';


-- Identify people who withdrew money from the Leggett Street ATM on the day of the theft.
SELECT people.name,
       people.license_plate,
       atm_transactions.account_number,
       atm_transactions.amount
FROM atm_transactions
JOIN bank_accounts
    ON atm_transactions.account_number = bank_accounts.account_number
JOIN people
    ON bank_accounts.person_id = people.id
WHERE atm_transactions.year = 2025
AND atm_transactions.month = 7
AND atm_transactions.day = 28
AND atm_transactions.atm_location = 'Leggett Street'
AND atm_transactions.transaction_type = 'withdraw';

-- Find the five earliest flights scheduled for July 29, 2025.
SELECT id, origin_airport_id, destination_airport_id,
       hour, minute
FROM flights
WHERE year = 2025
AND month = 7
AND day = 29
ORDER BY hour, minute
LIMIT 5;

-- Identify the origin and destination airports for the earliest flight.
SELECT *
FROM airports
WHERE id IN (8, 4);

-- Identify all passengers aboard the earliest flight from Fiftyville on July 29, 2025.
SELECT people.name,
       people.phone_number,
       people.license_plate,
       passengers.seat
FROM passengers
JOIN people
    ON passengers.passport_number = people.passport_number
WHERE passengers.flight_id = 36;

-- Identify the person who received Bruce's short phone call.
SELECT name, phone_number
FROM people
WHERE phone_number = '(375) 555-8161';

