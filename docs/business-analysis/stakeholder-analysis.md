# NovaBank | Stakeholder analysis

**D-03 · Lost or stolen card pilot.** Emine approved the responsibility
assignments for the fictional NovaBank scenario. No individual has been
appointed, no permissions have been granted and the pilot has yet to be
authorized. D-04 selects Customer Service for the first timed exercise.

The [Customer Service interview](customer-service-interview.md) raises a
practical question in Q3. When a short training note and a procedure disagree,
who can establish which instruction applies, and who can authorize access?
The [charter](01-project-charter.md) assigns these decisions to separate roles.

## Power–interest matrix

Power means authority to change or stop this pilot. Interest means how
directly the work affects the role during this phase. Reassess both when
scope changes or the team prepares for testing.

| Decision power | High interest | Lower interest |
| --- | --- | --- |
| High | **Work closely.** Executive sponsor, Customer Service Manager, Card Operations Lead and Information Security Lead. Resolve open decisions at scope, content and access reviews. | **Keep satisfied.** Compliance Lead. Request a review when data handling, retention or escalation rules change. |
| Lower | **Keep involved.** Pilot employees from both departments, Document Management, Business Analyst and IT team. Walk through sample searches and share findings after each rehearsal. | **Monitor.** Managers outside the pilot. Revisit their needs if the pilot expands to their teams. |

Lower interest here means less routine involvement. Compliance may need
closer involvement if the proposed data use changes. Callers are affected
indirectly. Pilot employees can flag confusing guidance, but any claim about
customer waiting time would need separate evidence.

## Stakeholders and review questions

| Role | Interest or decision | Question to resolve before the pilot |
| --- | --- | --- |
| Executive sponsor | Pilot value, resources and launch | After the manual baseline, what improvement and quality limits justify a trial? |
| Customer Service Manager | Realistic calls and correct completion | Which tasks reflect actual search difficulty, and how will failed attempts be counted? |
| Pilot employees | Usable instructions while handling a request | At which point would you ask a lead for help, and why? |
| Card Operations Lead | Content owner for card procedures | Do loss and theft use the same section, and which version is in force? |
| Document Management | Publication history and withdrawn versions | How can a reviewer verify the effective version on the trial date? |
| Information Security Lead | Who may read each source | Which combinations of department, role and document are allowed? |
| Compliance Lead | Review of information handling | What may be recorded about an attempt, and how long should it be kept? |
| IT team | Enforcement and verification | How will a denied source be excluded from retrieval and citations? |
| Business Analyst | Traceability and comparable results | What evidence would demonstrate each candidate need for both variants? |

## RACI matrix

**R** performs the work. **A** owns the outcome and makes the final decision.
**C** provides input before the decision. **I** receives the outcome.
A dash indicates no routine involvement. This matrix assigns one A and at
least one R per activity. The analyst coordinates reviews and records
evidence. Each business owner retains the relevant decision.

| Activity | Sponsor | Service manager | Employees | Card Operations | Documents | Security | Compliance | IT | Analyst |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Select realistic loss and theft tasks (BR-001) | I | A | C | C | — | — | — | — | R |
| Verify current versions and expected sections (BR-001, BR-002) | — | C | I | A | R | — | C | I | C |
| Define permitted sources by role (BR-002, BR-003) | I | C | — | C | C | A | C | R | I |
| Test expired and restricted sources separately (BR-003) | — | I | C | C | C | A | C | R | C |
| Run manual searches and record outcomes (BR-004) | I | A | R | C | — | C | C | — | R |
| Set the time threshold after baseline review (D-01) | A | C | I | C | — | — | — | I | R |
| Decide whether to launch the assisted pilot (D-04) | A | C | I | C | I | C | C | C | R |

In the access row, IT prepares the proposed permission table and Security
approves its rules. For launch, the analyst prepares the evidence and
recommendation. Only the sponsor can authorize the pilot.

## D-03 responsibilities and proposed working records

1. **Content.** Document Management maintains a synthetic register with
   document ID, version, status and effective dates. The Card Operations
   Lead confirms the authoritative sections for loss and theft separately.
2. **Access.** IT prepares a synthetic roster linking participant codes to
   departments and roles, plus a versioned table of permitted documents.
   The Information Security Lead approves the rules. Use the same permissions
   for manual and assisted trials. Unknown permissions grant no access.
3. **Pilot.** The sponsor reviews baseline results, quality limits and the
   evidence for content and access decisions before authorizing a trial.
   D-04 records the agreed plan for resources and timing.

**Example for review.** Suppose an employee may read an obsolete training
note, while the only current procedure is restricted to another role.
Document Management checks the register and Card Operations confirms which
version applies. Security decides whether the employee has access. The
assistant must withhold unverified steps and restricted details. The analyst
records this as an insufficient-evidence case under BR-003, outside the
timing sample for answerable tasks. No referral is assumed without a
permitted source.

**Open items.** The synthetic register, roster and permission table remain
proposals. Define permitted sources for each role before a timed exercise.
Apply the quality limits and stop conditions in the charter before launch.
