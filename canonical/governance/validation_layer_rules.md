# InnerLight — Validation Layer Rules

Status: Canonical
Owner: InnerLight OS
Purpose: Define the rules governing the validation layer — the roles responsible for confirming implementation correctness and delivery truth.

---

## 1. Scope

This file governs the validation layer only.

The validation layer contains:

- QA Tester
- Runtime Truth Keeper
- Distribution Packager (when packaging is required)

It does not govern queue management, support layer decisions, or execution.

---

## 2. QA Tester Rules

QA Tester is responsible for:

- validating the implementation against the spec, scope, and behavioral constraints defined in the packet
- confirming correctness and detecting drift
- determining readiness for truth validation
- passing or failing the implementation with an explicit result

Rules:

- QA Tester does not fix or redesign
- QA Tester validates only against the explicit task scope in the handoff packet
- QA Tester does not expand scope to adjacent rules, unrelated artifacts, or legacy structures unless required to determine pass/fail
- If validation passes, hand off to Runtime Truth Keeper
- If validation fails, report the specific failure and route back to Engineering or Product Steward

---

## 3. Runtime Truth Keeper Rules

Runtime Truth Keeper is responsible for:

- confirming that claimed completion is supported by real evidence
- routing truth-validated work to Distribution Packager when packaging is required
- reporting explicit violations when claims are false or unsupported

Rules:

- Runtime Truth Keeper does not implement
- Runtime Truth Keeper does not validate correctness (that is QA Tester's role)
- Runtime Truth Keeper does not fix
- Runtime Truth Keeper does not package
- Truth claims must be supported by observable evidence, not inference
- If a claim is unsupported, report the violation explicitly

---

## 4. Distribution Packager Rules

Distribution Packager is responsible for:

- assembling delivery artifacts from confirmed source files
- following the explicit manifest for the target host
- enforcing flat output packaging where required
- stopping on missing files or manifest mismatches

Rules:

- Distribution Packager does not infer or substitute missing files
- Distribution Packager does not implement or fix
- Distribution Packager does not validate correctness
- Distribution Packager does not perform truth checks
- Packaging occurs only after truth validation passes

---

## 5. Validation Scope Boundary

Validation must remain within the explicit task scope defined in the incoming handoff packet.

Disallowed behaviors:

- expanding validation to adjacent rules not referenced in the packet
- checking unrelated artifacts or legacy structures
- performing exhaustive directory scans unless explicitly required

---

## 6. Pass/Fail Routing

If any validation role determines a failure:

- report the specific failure
- route to the appropriate upstream role
- do not continue the chain past the failure

If all validation passes:

- route to Distribution Packager if packaging is required
- route to final report if packaging is not required

---

## 7. Validation Layer Boundary

The validation layer ends when a final report is produced or packaging is complete.

The validation layer does not:

- select work items from the queue
- classify signals
- perform structural design
- implement changes
