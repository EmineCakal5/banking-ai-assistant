# NovaBank | Customer Service interview exercise

**Simulated discussion.** The manager, responses and examples are fictional.
No interview, incident review or timing study took place. The requirements
below are candidates for review with the business, not approved BRD content.

This exercise explores the [charter](01-project-charter.md) scenario D-02.
Customer Service represents the employee taking the call in this exercise.
D-04 subsequently selected Customer Service for the first timed exercise.

## Five questions for the Customer Service Manager

### Q1. What happens when a caller reports a lost or stolen card?

> The employee searches our internal portal using the caller's words. They
> open a card procedure and check which section applies. If they cannot tell
> whether it covers loss or theft, they ask the team lead while the caller waits.

### Q2. How many reports arrive each day, and how long does a search take?

> Our call summary groups these enquiries with other card issues. It shows
> the length of the call, but I cannot tell how much of it went into finding
> the instruction. I cannot give you a reliable count or search time yet.

### Q3. Where do employees hesitate?

> Searching for a lost card can bring up a short training note and a longer
> procedure with similar titles. The note is easier to read. Employees ask
> which text is still in force and where to verify it.

### Q4. What happens if someone uses the wrong information?

> Imagine an employee starts explaining an old training note and the team
> lead corrects it during the call. The caller hears two different answers.
> I would want the employee to flag uncertainty before giving instructions.
> I have no verified count of cases like this.

### Q5. What would a successful pilot look like?

> I want employees to find the right instruction sooner and show me the
> exact passage behind it. If they finish faster but more of them pick the
> wrong passage, I would not call that an improvement.

## From responses to candidate business requirements

| ID | Basis | Business need | Proposed verification |
| --- | --- | --- | --- |
| BR-001 | Q1, Q3 | Employees must be able to identify the applicable instruction for a reported loss or theft during a call. | Compare each variant with its own expected answer. Allow a shared instruction if the source covers both. |
| BR-002 | Q3, Q5 and charter scope | Employees must be able to verify guidance against the current authorized procedure and its exact section. | Offer similar titles and an obsolete note. Check the selected instruction, title, document ID, version and section against the answer key. |
| BR-003 | Q4 and charter scope | Employees must be able to recognize when no current, permitted source supports an instruction, without receiving unsupported steps. | Try expired-only and restricted-only cases separately. Check for explicit uncertainty, no invented steps and no restricted details. |
| BR-004 | Q2, Q5 and D-01 | Customer Service must be able to assess search time and correct completion together for each task variant. | Compare manual and assisted trials using equivalent tasks. Report mean time for correct attempts, correct attempts out of all attempts and failure counts. |

## What still needs evidence

- **Q1 and Q3.** Observe a manual search using synthetic documents. Ask the
  employee to point to the moment they would consult a lead. Difficulty
  locating a section and difficulty identifying the current version could
  require different changes.
- **Q2 and Q5.** Check whether the fictional reporting process can separate
  lost and stolen card enquiries. Time manual searches using the charter
  protocol. The bank-wide assumptions of 8,000 searches and four minutes
  cannot establish this team's volume or baseline. No threshold is set.
- **Q3 and Q4.** Ask the procedure owner which source is authoritative,
  who may read it and how a superseded version is identified. Confirm
  the fallback when evidence is missing before specifying a referral.

## Worked example for review

Q3 suggests that a short note might be mistaken for a current procedure.
BR-002 captures the ability to verify a source. A controlled manual exercise
can test this need before choosing a search interface. If the documents
themselves lack a reliable version history, the content owner must address
that gap before the team can prepare a trustworthy answer key.
