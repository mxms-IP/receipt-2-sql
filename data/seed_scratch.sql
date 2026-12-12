-- seed_expenses.sql
-- Feeds your REAL ORM table, "expenses" (not a scratch table).
-- Run against your disposable TEST database only:
--   psql -d ExpenseDB_copy -f seed_expenses.sql
--
-- It does NOT drop or create the table (Alembic owns it) -- it only INSERTs.
-- Every row supplies its own id via gen_random_uuid(), because expenses.id
-- has no database-side default (the ORM generates ids in Python, not the DB).
--
-- Part A: ~25 hand-written rows with KNOWN totals (see EXPECTED at the bottom).
-- Part B: bulk rows generated from realistic templates (for EXPLAIN / index tests).
-- Bulk size: change the number on the \set line below (set to 0 for oracle only).

\set n 200000



-- =====================================================================
-- PART A: hand-written rows. Two test users + one legacy row.
--   A = 11111111-1111-1111-1111-111111111111
--   B = 22222222-2222-2222-2222-222222222222
-- needs_review follows YOUR validator: true when vendor is NULL,
-- category is 'Other', or confidence < 0.70.
-- =====================================================================
INSERT INTO expenses
  (id, user_id, request_id, amount, currency, category, vendor, date, description, confidence, raw_input, needs_review)
VALUES
-- ---- user A, November 2026 (PKR) ----
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(), 45000, 'PKR', 'Rent',              NULL,                    '2026-11-01', 'House rent',            0.90, 'ghar ka kiraya 45000 diya',                       true),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(),  450, 'PKR', 'Food & Dining',      'Student Biryani',       '2026-11-02', 'Lunch at Student Biryani', 0.92, 'spent 450 on lunch at Student Biryani',        false),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(), 3000, 'PKR', 'Fuel',              NULL,                    '2026-11-03', 'Petrol refill',         0.88, 'kal petrol dala 3 hazaar ka',                     true),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(), 4200, 'PKR', 'Grocery',           'Imtiaz',                '2026-11-05', 'Groceries from Imtiaz', 0.89, 'Imtiaz se 4200 ka saman liya',                    false),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(), 8500, 'PKR', 'Utilities',         NULL,                    '2026-11-07', 'Electricity bill',      0.90, 'bijli ka bill 8500',                              true),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(),  600, 'PKR', 'Food & Dining',     'student biryani',       '2026-11-08', 'Lunch',                 0.90, 'student biryani mein 600 ka khana',               false),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(),  650, 'PKR', 'Transport',         'Uber',                  '2026-11-10', 'Ride to office',        0.86, 'uber 650 office tak',                             false),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(), 1200, 'PKR', 'Mobile & Internet', 'Jazz',                  '2026-11-12', 'Mobile load',           0.89, 'Jazz load 1200',                                  false),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(),  200, 'PKR', 'Other',             NULL,                    '2026-11-14', 'Gave money to friend',  0.62, 'dost ko 200 rupay diye',                          true),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(), 1800, 'PKR', 'Grocery',           'Imtiaz Super Market',   '2026-11-15', 'Groceries',             0.88, 'Imtiaz Super Market se 1800 ka saman',            false),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(),  780, 'PKR', 'Healthcare',        NULL,                    '2026-11-18', 'Medicine',              0.85, 'dawai li 780 ki',                                 true),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(),  120, 'PKR', 'Food & Dining',     NULL,                    '2026-11-20', 'Tea',                   0.80, 'chai 120',                                        true),
-- one input, two expenses, same request_id
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', 'aaaaaaaa-0000-0000-0000-000000000001',  600, 'PKR', 'Food & Dining', NULL, '2026-11-21', 'Food expense',  0.90, 'Aj meine 600 ka khana khaya, 500 gari ka karaya diya', true),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', 'aaaaaaaa-0000-0000-0000-000000000001',  500, 'PKR', 'Transport',     NULL, '2026-11-21', 'Vehicle fare',  0.86, 'Aj meine 600 ka khana khaya, 500 gari ka karaya diya', true),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(), 1500, 'PKR', 'Entertainment',     'Netflix',               '2026-11-22', 'Netflix subscription',  0.88, 'Netflix 1500',                                    false),
-- big outlier, for top-N
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(), 185000, 'PKR', 'Education',       'Dell',                  '2026-11-25', 'Laptop for studies',    0.75, 'laptop liya 185000 ka Dell ka',                   false),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(),  900, 'PKR', 'Food & Dining',     'KFC',                   '2026-11-30', 'Zinger meal at KFC',    0.91, 'KFC se 900 ka zinger meal',                       false),
-- ---- user A, outside November ----
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(),  350, 'PKR', 'Food & Dining',     NULL,                    '2026-12-01', 'Lunch',                 0.80, 'lunch 350',                                       true),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(), 3500, 'PKR', 'Fuel',              'Shell',                 '2026-12-02', 'Petrol refill at Shell',0.90, 'Shell se 3500 ka petrol',                         false),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(),  500, 'PKR', 'Food & Dining',     'KFC',                   '2026-10-31', 'KFC',                   0.90, 'KFC 500',                                         false),
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(), 9200, 'PKR', 'Utilities',         NULL,                    '2026-10-15', 'Electricity bill',      0.90, 'bijli ka bill 9200',                              true),
-- ---- user A, a different currency: must NEVER be added to PKR totals ----
(gen_random_uuid(), '11111111-1111-1111-1111-111111111111', gen_random_uuid(),   20, 'USD', 'Entertainment',     'ChatGPT',               '2026-11-16', 'ChatGPT subscription',  0.88, 'paid 20 dollars for ChatGPT subscription',        false),
-- ---- user B (must never show up in A's results) ----
(gen_random_uuid(), '22222222-2222-2222-2222-222222222222', gen_random_uuid(),  500, 'PKR', 'Food & Dining',     'Cafe',                  '2026-11-03', 'Cafe',                  0.90, 'cafe mein 500 diye',                              false),
(gen_random_uuid(), '22222222-2222-2222-2222-222222222222', gen_random_uuid(),  100, 'PKR', 'Other',             NULL,                    '2026-11-05', 'Unclear expense',       0.40, 'something something maybe 100',                   true),
(gen_random_uuid(), '22222222-2222-2222-2222-222222222222', gen_random_uuid(), 2000, 'PKR', 'Grocery',           'Imtiaz',                '2026-11-10', 'Groceries from Imtiaz', 0.89, 'Imtiaz se 2000 ka saman',                         false),
-- ---- legacy row: saved before user_id existed ----
(gen_random_uuid(), NULL,                                   gen_random_uuid(),  300, 'PKR', 'Food & Dining',     NULL,                    '2026-11-04', 'Lunch',                 0.80, 'lunch 300',                                       true);

-- =====================================================================
-- PART B: bulk rows from realistic templates.
-- Real input is messy: Roman Urdu, no vendor most of the time, vendor
-- spelled differently each time ("Imtiaz" / "imtiaz" / "Imtiaz Super Market"),
-- many small amounts, a few big ones, mostly PKR, dates skewed to recent.
-- Bulk users are md5-based ids; user #0 is used in the EXPLAIN examples.
-- (Bulk rows are one expense per input; multi-expense inputs are only in Part A.)
-- =====================================================================
CREATE TEMP TABLE tpl_raw (
    id          serial,
    weight      numeric,
    raw_fmt     text,
    category    text,
    vendors     text[],
    description text,
    currency    text,
    amt_min     numeric,
    amt_max     numeric,
    amt_step    numeric,
    conf_min    numeric,
    conf_max    numeric
);

INSERT INTO tpl_raw (weight, raw_fmt, category, vendors, description, currency, amt_min, amt_max, amt_step, conf_min, conf_max) VALUES
(6,   'spent {amt} on lunch at Student Biryani',  'Food & Dining',     ARRAY['Student Biryani','student biryani'],                      'Lunch at Student Biryani',   'PKR',   300,    900,   10, 0.88, 0.95),
(8,   '{amt} ki chai pi',                         'Food & Dining',     NULL,                                                            'Tea',                        'PKR',    80,    400,   10, 0.78, 0.88),
(4,   'KFC se {amt} ka zinger meal',              'Food & Dining',     ARRAY['KFC'],                                                    'Zinger meal at KFC',         'PKR',   700,   2200,   10, 0.88, 0.94),
(3,   'dinner kiya {amt} ka Savour Foods mein',   'Food & Dining',     ARRAY['Savour Foods','savour foods'],                            'Dinner at Savour Foods',     'PKR',   900,   3500,   50, 0.86, 0.93),
(5,   'foodpanda order {amt}',                    'Food & Dining',     ARRAY['Foodpanda','foodpanda'],                                  'Food delivery order',        'PKR',   600,   2500,   10, 0.85, 0.93),
(5,   'lunch {amt} aaj',                          'Food & Dining',     NULL,                                                            'Lunch',                      'PKR',   250,    800,   10, 0.75, 0.86),
(6,   'Imtiaz se {amt} ka saman liya',           'Grocery',           ARRAY['Imtiaz','imtiaz','Imtiaz Super Market','Imtiaz Supermarket'], 'Groceries from Imtiaz',    'PKR',  1500,  18000,   10, 0.86, 0.93),
(6,   'sabzi {amt}',                              'Grocery',           NULL,                                                            'Vegetables',                 'PKR',   300,   2200,   10, 0.80, 0.90),
(3,   'Carrefour se {amt} ki grocery',            'Grocery',           ARRAY['Carrefour'],                                              'Grocery shopping',           'PKR',  2000,  15000,   10, 0.86, 0.93),
(4,   'doodh dahi {amt}',                         'Grocery',           NULL,                                                            'Milk and yogurt',            'PKR',   200,    900,   10, 0.78, 0.88),
(7,   'kal petrol dala {amt} ka',                 'Fuel',              NULL,                                                            'Petrol refill',              'PKR',  1000,   6000,  100, 0.84, 0.90),
(3,   'Shell se {amt} ka petrol',                 'Fuel',              ARRAY['Shell','shell'],                                          'Petrol refill at Shell',     'PKR',  1500,   7000,  100, 0.88, 0.94),
(5,   'uber {amt} office tak',                    'Transport',         ARRAY['Uber','uber'],                                            'Ride to office',             'PKR',   250,   1500,   10, 0.84, 0.92),
(4,   'careem ride {amt}',                        'Transport',         ARRAY['Careem','careem'],                                        'Careem ride',                'PKR',   200,   1800,   10, 0.84, 0.92),
(3,   'rickshaw {amt}',                           'Transport',         NULL,                                                            'Rickshaw fare',              'PKR',   150,    700,   10, 0.75, 0.85),
(3,   'bijli ka bill {amt}',                      'Utilities',         NULL,                                                            'Electricity bill',           'PKR',  3500,  24000,   10, 0.85, 0.92),
(1.5, 'gas ka bill {amt} bhara',                  'Utilities',         NULL,                                                            'Gas bill',                   'PKR',   800,   6000,   10, 0.82, 0.90),
(3,   'Jazz load {amt}',                          'Mobile & Internet', ARRAY['Jazz','jazz'],                                            'Mobile load',                'PKR',   100,   1500,   50, 0.85, 0.92),
(1.5, 'Nayatel internet bill {amt}',              'Mobile & Internet', ARRAY['Nayatel'],                                                'Internet bill',              'PKR',  3000,   6500,  100, 0.88, 0.94),
(3,   'dawai li {amt} ki',                        'Healthcare',        NULL,                                                            'Medicine',                   'PKR',   300,   4000,   10, 0.80, 0.88),
(1.5, 'doctor ki fees {amt}',                     'Healthcare',        NULL,                                                            'Doctor consultation',        'PKR',  1000,   4000,  100, 0.82, 0.90),
(1,   'school fees {amt} jama karwayi',          'Education',         NULL,                                                            'School fees',                'PKR',  8000,  35000,  500, 0.85, 0.92),
(1.5, 'Khaadi se kapre {amt} ke',                 'Clothing',          ARRAY['Khaadi','khaadi'],                                        'Clothes at Khaadi',          'PKR',  2500,  14000,  100, 0.86, 0.93),
(1,   'movie tickets {amt}',                      'Entertainment',     NULL,                                                            'Movie tickets',              'PKR',  1200,   4500,  100, 0.80, 0.88),
(1,   'Netflix {amt}',                            'Entertainment',     ARRAY['Netflix'],                                                'Netflix subscription',       'PKR',  1000,   1500,  100, 0.88, 0.94),
(2,   'haircut {amt}',                            'Personal Care',     NULL,                                                            'Haircut',                    'PKR',   300,   1500,   50, 0.80, 0.88),
(1,   'ghar ka kiraya {amt} diya',                'Rent',              NULL,                                                            'House rent',                 'PKR', 25000,  80000, 2500, 0.88, 0.94),
(1,   'maid ko {amt} diye',                       'Household',         NULL,                                                            'Maid salary',                'PKR',  5000,  15000,  500, 0.80, 0.88),
(1.5, 'bulb aur pankha {amt} ka liya',            'Household',         NULL,                                                            'Household items',            'PKR',   400,   5000,   50, 0.76, 0.86),
(2,   'dost ko {amt} rupay diye',                 'Other',             NULL,                                                            'Gave money to friend',       'PKR',   200,   5000,  100, 0.55, 0.64),
(1.5, 'something something maybe {amt} or more', 'Other',             NULL,                                                            'Unclear expense',            'PKR',   200,   1500,   50, 0.30, 0.50),
(0.8, 'paid {amt} dollars for ChatGPT subscription','Entertainment',  ARRAY['ChatGPT'],                                                'ChatGPT subscription',       'USD',    20,     20,    1, 0.86, 0.92),
(0.5, 'dubai mein {amt} dirham ka khana khaya',   'Food & Dining',     NULL,                                                            'Meal in Dubai',              'AED',    25,    180,    5, 0.78, 0.86);

-- cumulative weights, so a random number in [0, total) picks a template by weight
CREATE TEMP TABLE tpl AS
SELECT *, sum(weight) OVER (ORDER BY id) - weight AS lo, sum(weight) OVER (ORDER BY id) AS hi
FROM tpl_raw;

-- one row of random numbers per generated expense, frozen in a table
CREATE TEMP TABLE draws AS
SELECT n,
       random() * (SELECT sum(weight) FROM tpl_raw) AS r,
       random() AS r_amt, random() AS r_var, random() AS r_conf, random() AS r_day
FROM generate_series(1, :n) AS n;

WITH p AS (
  SELECT d.n, t.category, t.currency, t.description, t.raw_fmt,
         (t.amt_min + t.amt_step * floor(power(d.r_amt, 1.6) * (floor((t.amt_max - t.amt_min) / t.amt_step) + 1)))::numeric(12,2) AS amt,
         CASE WHEN t.vendors IS NULL THEN NULL
              ELSE t.vendors[1 + floor(d.r_var * cardinality(t.vendors))::int] END AS vendor,
         round((t.conf_min + d.r_conf * (t.conf_max - t.conf_min))::numeric, 2)::float8 AS conf,
         CASE WHEN t.category = 'Rent'
              THEN LEAST(current_date, date_trunc('month', current_date - floor(power(d.r_day, 1.3) * 420)::int)::date + floor(d.r_var * 5)::int)
              ELSE current_date - floor(power(d.r_day, 1.3) * 420)::int END AS dt,
         d.r_var, d.r_conf
  FROM draws d JOIN tpl t ON d.r >= t.lo AND d.r < t.hi
)
INSERT INTO expenses
  (id, user_id, request_id, amount, currency, category, vendor, date, description, confidence, raw_input, needs_review, created_at, updated_at)
SELECT gen_random_uuid(),
       md5('user' || (n % 2000))::uuid,
       gen_random_uuid(),
       amt, currency, category, vendor, dt, description, conf,
       replace(raw_fmt, '{amt}', amt::bigint::text),
       (conf < 0.70 OR category = 'Other' OR vendor IS NULL),      -- same rule as your validator
       LEAST(now(), dt::timestamp + make_interval(hours => 7 + floor(r_var * 16)::int, mins => floor(r_conf * 60)::int)),
       LEAST(now(), dt::timestamp + make_interval(hours => 7 + floor(r_var * 16)::int, mins => floor(r_conf * 60)::int))
FROM p;

ANALYZE expenses;

-- =====================================================================
-- QUICK LOOK (read these to sanity-check the data)
-- =====================================================================
\echo
\echo '--- rows, users, date range ---'
SELECT count(*) AS rows, count(DISTINCT user_id) AS users, min(date), max(date) FROM expenses;

\echo '--- how many rows are flagged needs_review (your validator rule) ---'
SELECT needs_review, count(*), round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct
FROM expenses GROUP BY needs_review ORDER BY needs_review;

\echo '--- currency mix ---'
SELECT currency, count(*) FROM expenses GROUP BY currency ORDER BY 2 DESC;

\echo '--- same vendor, different spelling (bulk) ---'
SELECT vendor, count(*) FROM expenses WHERE lower(vendor) LIKE '%imtiaz%' GROUP BY vendor ORDER BY 2 DESC;

-- =====================================================================
-- EXPECTED for user A (11111111-...), PKR only, 2026-11-01 .. 2026-11-30
--   rows: 17   total: 255,000   flagged (needs_review=true): 8 rows = 58,700
--                               not flagged: 9 rows = 196,300
--   by category: Education 185000, Rent 45000, Utilities 8500, Grocery 6000,
--     Fuel 3000, Food & Dining 2670, Entertainment 1500, Mobile & Internet 1200,
--     Transport 1150, Healthcare 780, Other 200
--   top expense: laptop 185000, then rent 45000
--   USD: one row of 20 (must be reported separately, never added to PKR)
--   Not in the range: 2026-10-31, 2026-10-15, 2026-12-01, 2026-12-02
--   User B and the NULL-user_id row must never appear in A's numbers.
-- =====================================================================