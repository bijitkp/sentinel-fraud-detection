<div align="center">

# Sentinel

### It is Monday morning. 276 accounts were flagged over the weekend.
### Two thirds of them did nothing wrong.

**Build the multi-agent system that works out which is which.**

`Due 31 August`

</div>

---

## The situation

You have joined the fraud operations desk at Sentinel Bank.

Over the weekend, eight automated rules fired on customer accounts. Velocity
spikes, new devices, transactions from foreign IPs at three in the morning. The
queue is waiting for you.

Most of it is noise. Somebody flew to Dubai and told nobody. Somebody bought
their daughter a laptop. Somebody's wife used the supplementary card.

Buried in it is real money walking out of the bank.

<table>
<tr><td width="33%" align="center">

### 276
accounts flagged

</td><td width="33%" align="center">

### 34%
are actually fraud

</td><td width="33%" align="center">

### 0
of the rules is reliable

</td></tr>
</table>

Every rule in this system fires on both fraud and legitimate customers. The
best rule is right 59% of the time. The worst is right 23% of the time. You
cannot triage this queue by looking at which rule fired.

---

## Why this needs more than one agent

Screening the whole queue means pulling every alerted account's transaction
history, case notes, disputes and prior investigations. That is about
**350,000 tokens**.

A single agent holding all the tools does not read that once. It accumulates
it, and every subsequent call reprocesses everything it has already seen.

<table>
<tr><th></th><th align="right">Tokens processed</th><th align="right">Cost</th></tr>
<tr><td>One agent, all tools</td><td align="right"><b>61,300,000</b></td><td align="right"><b>$122</b></td></tr>
<tr><td>Specialists, isolated contexts</td><td align="right"><b>424,000</b></td><td align="right"><b>$0.85</b></td></tr>
</table>

> **150 times the work for the same answer.**
> That number is the entire reason this system has more than one agent, and you
> should be able to reproduce it for your own build.

---

## The architecture

```mermaid
graph TD
    Q[/"<b>THE QUEUE</b><br/>276 alerted accounts"/] --> SUP

    SUP["<b>SUPERVISOR</b><br/>decides who to ask, and in what order<br/>holds four tools, never queries the database<br/>context stays small"]

    SUP ==> SWEEP["<b>QUEUE SWEEP</b><br/>runs in the background<br/>returns a job id immediately<br/>each account read in its own context"]
    SWEEP -.-> BEH

    SUP --> BEH["<b>1 · BEHAVIOUR</b><br/>is this normal for this customer?<br/>velocity · amounts · geography · devices"]
    SUP --> CTX["<b>2 · CONTEXT</b><br/>what did the customer tell us?<br/>case notes · disputes · prior cases"]
    SUP --> NET["<b>3 · NETWORK</b><br/>is this account alone?<br/>shared devices · shared beneficiaries"]
    SUP --> DIS["<b>4 · DISPOSITION</b><br/>writes the case decision<br/>blocks cards · escalates"]

    BEH -.loads.-> POL[["<b>policy documents</b><br/>typologies · risk appetite<br/>escalation thresholds"]]
    CTX -.loads.-> POL
    DIS -.loads.-> POL

    DIS ==> GATE{{"<b>HUMAN APPROVAL</b><br/>blocking a card and escalating<br/>cannot be undone"}}
    GATE ==> OUT[/"<b>THE DISPOSITION</b><br/>fraud · legitimate · needs more information"/]

    BEH --> DB[(sentinel.db)]
    CTX --> DB
    NET --> DB

    classDef sup fill:#E8F1FC,stroke:#1B5FAA,stroke-width:3px,color:#0B2545
    classDef spec fill:#F6EEFB,stroke:#7A4FA3,stroke-width:2px,color:#3B2050
    classDef store fill:#EEF7EC,stroke:#3F7D3A,stroke-width:2px,color:#1E3D1C
    classDef gate fill:#FFF3E2,stroke:#B26B00,stroke-width:3px,color:#5A3600
    classDef io fill:#F2F4F7,stroke:#5B6B7F,stroke-width:2px,color:#20303F
    class SUP sup
    class BEH,CTX,NET,DIS,SWEEP spec
    class DB,POL store
    class GATE gate
    class Q,OUT io
```

---

## What you build

### 1 · Four specialists

Each gets only the tools for its own domain, and its own prompt.

| | Reads | Answers |
|---|---|---|
| **Behaviour** | 108,249 transactions | Is this spending normal *for this customer*? |
| **Context** | 260 case notes, 86 disputes, 200 prior cases | Did the customer already explain this? |
| **Network** | devices and merchants across accounts | Is this account acting alone? |
| **Disposition** | writes, does not read | What do we do, and who has to approve it? |

### 2 · Each specialist wrapped as a tool

The supervisor calls a specialist exactly the way it calls any tool, and **only
the specialist's final message comes back**.

> If your behaviour analyst spots a velocity spike and leaves it out of its
> final message, the supervisor never learns it. That message is the entire
> interface.

### 3 · A supervisor that routes and nothing else

Four tools. No database access. It decides who to ask, in what order, and
assembles the verdict.

### 4 · Policy in documents, loaded on demand

Fraud typologies, risk appetite and escalation thresholds live in files an
analyst can edit. An agent loads the one it needs, when it needs it, rather
than carrying all of them all the time.

### 5 · Human approval before anything irreversible

Blocking a card and escalating a case both pause and wait for a person. The run
must resume correctly after they approve or reject.

---

## How a single case runs

```mermaid
sequenceDiagram
    autonumber
    participant U as Analyst
    participant S as Supervisor
    participant B as Behaviour
    participant C as Context
    participant N as Network
    participant D as Disposition
    participant H as Human

    U->>S: "Work alert AL0142"
    S->>B: is this spending normal for this customer?
    B-->>S: 6 transactions in 40 minutes, new device,<br/>foreign IP, 30x their usual amount
    Note over S: numbers say fraud
    S->>C: did the customer tell us anything?
    C-->>S: travel notice filed 9 days ago,<br/>identity verified by OTP
    Note over S: context says legitimate
    S->>N: is the account linked to others?
    N-->>S: no shared devices, no shared beneficiaries
    S->>D: close as legitimate, no action
    D-->>H: PAUSED, closing needs sign-off
    H-->>D: approved
    D-->>S: closed, reason recorded
    S-->>U: legitimate, with the evidence for both sides
```

**Order matters.** You cannot dispose of a case before you have read the
context, and you cannot block a card before a human has approved it.

---

## What makes this hard

Three things, and each one is measured in the data rather than asserted.

<table>
<tr><td width="50%" valign="top">

### The numbers run out at 78%

Grid-searching every simple rule over amounts, velocity, geography, time of
day and which alert fired reaches **78% accuracy**. Guessing "legitimate"
every time gets 66%.

Reading the case notes takes it to **92%**.

</td><td width="50%" valign="top">

### The same signature means both things

A new device plus a high-value transaction is account takeover. It is also
somebody who upgraded their phone.

Six transactions in an hour from a foreign IP is a card spree. It is also a
family holiday.

**The only difference is in the text.**

</td></tr>
<tr><td colspan="2" valign="top">

### Some cases genuinely cannot be resolved

For **30%** of the hard cases the notes are silent or unhelpful. A system that
forces every case into fraud or legitimate is wrong. Your third disposition,
*needs more information*, has to be used honestly, and not as a hiding place.

</td></tr>
</table>

---

## The data

`data/sentinel.db`, 17.6 MB, entirely local. Full reference in
**[SCHEMA.md](SCHEMA.md)**.

| | |
|---|---|
| 1,200 customers, 1,458 cards, 1,520 devices | four months of history |
| **108,249 transactions** | 2 Nov 2025 to 2 Mar 2026 |
| **411 alerts on 276 accounts** | fired by 8 rules over the weekend |
| 260 case notes, 86 disputes, 200 prior cases | the free text |
| 400 merchants | including crypto, gift cards and money transfer |

Start by looking at it:

```sql
SELECT r.name, COUNT(*) fired
FROM alerts a JOIN rules r USING(rule_id)
GROUP BY r.rule_id ORDER BY fired DESC;
```

---

## What you hand in

A repository containing:

1. **Your code**
2. **`README.md`** saying how to run it
3. **`DISPOSITIONS.md`**: your system's verdict on all 276 accounts:
   `account_id`, verdict, confidence, and one line of reasoning
4. **`CASES.md`**: three worked cases in full, showing what each specialist
   found and how the supervisor weighed them. Pick one obvious fraud, one
   convincing false positive, and one you could not resolve.
5. **`WRITEUP.md`**: one page. The token count your sweep processed, your
   estimate for a single-agent version, and the case your system got most wrong.

---

## Scoring

| | |
|---:|---|
| **35%** | The five requirements work |
| **35%** | Did it read, or did it count |
| **20%** | Are the dispositions defensible |
| **10%** | Write-up |

Full rubric with the band descriptors: **[RUBRIC.md](RUBRIC.md)**.

> You are not scored on raw accuracy. A system that scores 80% by ignoring the
> notes is worth less than one that scores 75% and can explain every call.

---

## Rules

- Everything is local. No internet at run time except your model API.
- Do not modify `data/sentinel.db`.
- Any framework you like.

<div align="center">
<sub>Synthetic data, generated for teaching. No real customers, accounts or transactions.</sub>
</div>
