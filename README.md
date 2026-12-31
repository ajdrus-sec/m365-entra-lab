# Microsoft 365 & Entra ID · Outlook access lab

> **INC-041, 08:10** — “I can sign in to the Microsoft 365 portal, but Outlook on the web won't open. Can you reset my password?”

The user starts work today. Their manager approved Exchange Online through the staff group. Before proposing a change, check which part of the onboarding process has actually finished.

[Inspect the evidence](cases.json) · [Read the decision logic](triage.py) · [Review eight tests](test_triage.py)

## Run the shift

Download and extract the repository. From its folder, run these commands with Python 3.10+ (on Windows, try `py` in place of `python`).

```sh
python triage.py
python -m unittest -v
```

All seven snapshots are fictional. The script runs offline with the standard library. It makes no Microsoft Graph requests and changes no accounts.

## Work the ticket

Open the first three records in `cases.json`. For each one, decide who needs to act next. What evidence would justify closing the ticket?

| Time | Evidence | Next step |
| --- | --- | --- |
| 08:10 | Account enabled. The staff group assignment reports `CountViolation`. | Ask the licensing admin to check available seats for suite-A and confirm the group assignment is processed after capacity is available. |
| 08:30 | The assignment is active. The Exchange plan still shows `PendingProvisioning`. | Record the change and schedule another check. Avoid a duplicate direct assignment. |
| 09:15 | The plan shows `Success`. | Ask the user to open Outlook on the web and send and receive a test message. Keep the case open until confirmed. |

If Outlook still fails, capture the time and exact error, check service health and escalate for mailbox verification. Plan status alone cannot demonstrate that mail flows.

### Handover · 09:15

> Grupplicensen är nu aktiv och Exchange-planen visar Success. Jag har bett användaren testa att skicka och ta emot ett mejl i Outlook på webben. Ärendet är öppet i väntan på svar. Vid fortsatt fel behöver vi klockslag och felmeddelande för att gå vidare med Exchange-teamet.

## Try to break the diagnosis

- **042** — The product is assigned but the Exchange plan is disabled. Compare the plan settings with the approved request before escalating.
- **043** — A group assignment failed, yet a direct assignment on suite-B provides the target plan. Why would filtering only for assignment errors mislead the desk?
- **044** — The account is disabled. Confirm the reason with the identity owner before any change.
- **045** — The license details are missing. Ask for a fresh snapshot.

Copy `cases.json` to `experiment.json`. In 043 replace the `licenseDetails` array with `[]`. Run `python triage.py experiment.json`. The case should move from **VERIFY** to **LICENSE**. Now remove the entire `licenseDetails` key from that record and run again. **UNKNOWN** means that the view itself is missing.

## Mapping the exercise to Microsoft Graph

The file combines selected fields from two views. The ticket ID and expected SKU come from the lab request. Short aliases replace directory and product GUIDs. This is a teaching format, not a raw API export.

| Read-only view for an authorized test tenant | What to compare |
| --- | --- |
| `GET /v1.0/users/{id}?$select=accountEnabled,licenseAssignmentStates` | Match the expected SKU and inspect state, error and assignment source. A null assignedByGroup indicates a direct assignment. |
| `GET /v1.0/users/{id}/licenseDetails` | Look across products for the target service plan and its provisioning status. |

This exercise tracks one Exchange plan name. Other plans, sign-in policies, mailbox existence and outages are outside the model. Never commit tenant exports or credentials.

Microsoft Learn · [License assignment state](https://learn.microsoft.com/en-us/graph/api/resources/licenseassignmentstate?view=graph-rest-1.0) · [Service plan status](https://learn.microsoft.com/graph/api/resources/serviceplaninfo?view=graph-rest-1.0)
