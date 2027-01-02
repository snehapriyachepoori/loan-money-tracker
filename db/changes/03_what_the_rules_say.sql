-- Change 3, 2 January 2027. Needed by app/rules.py (build step 6).

-- ---------- 1. What should a person do? ----------
ALTER TABLE results ADD COLUMN action text NOT NULL DEFAULT 'none' CHECK (action IN ('none', 'look', 'ask'));
ALTER TABLE results ADD COLUMN warnings text[] NOT NULL DEFAULT '{}';
GRANT UPDATE ON results TO loan_job;                          -- the bank may correct a day. The old result stays in history

-- ---------- 2. Strong signs, kept away from the loan manager (V11) ----------
-- Why: a manager can read the results of own loans. Written there, a strong sign could warn the wrong person.
-- This is only a sign. A person decides if it becomes a private case.
CREATE TABLE private_signs (
    loan_id      text NOT NULL REFERENCES loans,
    day          date NOT NULL,
    rule_version text NOT NULL,
    sign         text NOT NULL CHECK (btrim(sign) <> ''),
    papers       text[] NOT NULL,
    PRIMARY KEY (loan_id, day, rule_version, sign)
);
ALTER TABLE private_signs ENABLE ROW LEVEL SECURITY;
ALTER TABLE private_signs FORCE ROW LEVEL SECURITY;
CREATE POLICY job ON private_signs TO loan_job USING (true) WITH CHECK (true);
CREATE POLICY see ON private_signs FOR SELECT TO loan_app USING ((SELECT my_role()) IN ('fraud', 'audit'));
GRANT SELECT ON private_signs TO loan_app;
GRANT SELECT, INSERT ON private_signs TO loan_job;
CREATE TRIGGER keep_history AFTER UPDATE OR DELETE ON private_signs FOR EACH ROW EXECUTE FUNCTION write_history();
-- History must not give the secret away either.
ALTER POLICY see ON history USING (
       (SELECT my_role()) = 'audit'
    OR (loan_id IN (SELECT loan_id FROM loans) AND (table_name NOT IN ('private_cases', 'private_signs') OR (SELECT my_role()) = 'fraud')));
