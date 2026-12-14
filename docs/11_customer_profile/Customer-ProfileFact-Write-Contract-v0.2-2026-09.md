# ProfileFact Durable Write Contract — current replacement

**Status:** Replaces the September 2026 draft. Updated 2026-12-14 by the project owner.

## Scope

ProfileFact is a durable, versioned customer fact. It is not a diagnosis and does not automatically become a recommendation.

## Write and read rules

- CREATE, SUPERSEDE and LIST_ACTIVE have no customer-wide storage gate.
- Each operation requires a valid customer identity, operator authorization, customer ownership, supported attribute key, valid value state and provenance, and an append-only mutation audit.
- REVOKE is an operator-controlled fact lifecycle action. It changes the fact state and preserves the previous record and audit history.
- No customer storage flag, date, prompt, checkbox, API property or service dependency is part of this contract.
- Operator authorization and customer ownership remain mandatory. Removing the storage gate does not make customer records public.

## Lifecycle

- **CREATE:** creates one ACTIVE fact.
- **SUPERSEDE:** creates a new ACTIVE version and marks the prior version SUPERSEDED.
- **REVOKE:** marks the selected fact REVOKED; it does not physically delete history.
- **LIST_ACTIVE:** returns ACTIVE facts belonging to the authorized customer.

## Validation

- KNOWN requires a non-empty value.
- UNKNOWN, PREFER_NOT_TO_SAY and NOT_APPLICABLE may have no value.
- Provenance and status must belong to the supported enumerations.
- A fact from one customer can never be read or changed through another customer's identity.
- All lifecycle mutations are audited.

## Acceptance

Tests must cover successful create/read/supersede/revoke, ownership rejection, invalid values, audit records, and persistence across a new database session. No test or runtime path may require a customer storage decision.
