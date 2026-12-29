-- Change 1, 29 December 2026. Found while planning the follow-up practice data.
-- schema.sql stays as it was. Changes are added after it, in order, by db/setup.py. Each runs only once.

-- ---------- 1. The money in the borrower's account ----------
-- Why: "is there enough for the next repayment?" could not be answered.
CREATE TABLE balances (
    borrower_id text NOT NULL REFERENCES borrowers,
    day         date NOT NULL,
    balance     bigint NOT NULL,                              -- may be below zero. No row = we do not know, which is not the same as 0
    PRIMARY KEY (borrower_id, day)
);
ALTER TABLE balances ENABLE ROW LEVEL SECURITY;
ALTER TABLE balances FORCE ROW LEVEL SECURITY;
CREATE POLICY job ON balances TO loan_job USING (true) WITH CHECK (true);
CREATE POLICY see ON balances FOR SELECT TO loan_app USING (borrower_id IN (SELECT borrower_id FROM borrowers));   -- same people who may see the borrower
GRANT SELECT ON balances TO loan_app;
GRANT SELECT, INSERT, UPDATE ON balances TO loan_job;
CREATE TRIGGER keep_history AFTER UPDATE OR DELETE ON balances FOR EACH ROW EXECUTE FUNCTION write_history();

-- ---------- 2. A promised paper arrives while we are watching ----------
-- Why: watching could only go back to "new". An honest borrower who kept the promise had to be asked again.
-- Only new: 'watching to answered'. All other lines are the same as in schema.sql.
CREATE OR REPLACE FUNCTION follow_up_guard() RETURNS trigger LANGUAGE plpgsql SET search_path = public, pg_temp AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.state <> 'new' OR NEW.decision IS NOT NULL OR NEW.decided_by IS NOT NULL OR NEW.checked_by IS NOT NULL THEN
            RAISE EXCEPTION 'a question must start as new, without a decision'; END IF;
        RETURN NEW;
    END IF;
    IF NEW.loan_id <> OLD.loan_id THEN RAISE EXCEPTION 'a question cannot move to another loan'; END IF;
    IF NEW.state = OLD.state AND OLD.state = 'closed' THEN RAISE EXCEPTION 'a closed question must be opened again first'; END IF;
    IF NEW.state <> OLD.state THEN
        IF OLD.state || ' to ' || NEW.state NOT IN ('new to asked', 'new to higher', 'asked to answered', 'asked to higher', 'answered to closed',
            'answered to watching', 'answered to higher', 'watching to new', 'watching to answered', 'higher to closed', 'closed to new') THEN
            RAISE EXCEPTION 'this move is not allowed: % to %', OLD.state, NEW.state; END IF;
        IF NEW.state = 'higher' AND session_user <> 'loan_job' THEN RAISE EXCEPTION 'only the clock moves a question higher'; END IF;
        IF NEW.state IN ('closed', 'watching') AND me() IS NULL THEN RAISE EXCEPTION 'only a person may do this'; END IF;
        IF NEW.state = 'new' THEN NEW.decision := NULL; NEW.decided_by := NULL; NEW.checked_by := NULL; RETURN NEW; END IF;   -- old decision stays in history
    END IF;
    IF NEW.decision IS DISTINCT FROM OLD.decision THEN
        IF NEW.decided_by IS DISTINCT FROM me() THEN RAISE EXCEPTION 'sign a decision with your own name'; END IF;
        IF OLD.checked_by IS NOT NULL THEN RAISE EXCEPTION 'this decision was already checked'; END IF;
    END IF;
    IF NEW.decided_by IS DISTINCT FROM OLD.decided_by AND NEW.decided_by IS DISTINCT FROM me() THEN RAISE EXCEPTION 'sign a decision with your own name'; END IF;
    IF NEW.checked_by IS DISTINCT FROM OLD.checked_by AND NEW.checked_by IS DISTINCT FROM me() THEN RAISE EXCEPTION 'sign a check with your own name'; END IF;
    RETURN NEW;
END $$;
