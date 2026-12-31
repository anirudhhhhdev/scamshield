# Project architecture

ScamShield has three parts: a website, an API that holds the model, and a database. Details of each part are in
[TECHNICAL_DOCUMENTATION.md](TECHNICAL_DOCUMENTATION.md).

## System

```mermaid
flowchart LR
    U[Visitor's browser] -->|HTTPS| V[Website<br/>React, on Vercel]
    V -->|/api/* is forwarded| R[API<br/>FastAPI in Docker, on Render]
    R --> M[(Model file<br/>scikit-learn, inside the image)]
    R -->|accounts, saved checks, reports| D[(MongoDB Atlas)]
    R -.->|optional, off without a key| G[Google Safe Browsing]
    R -.->|optional, off without a key| B[Brevo e-mail]
```

The browser only talks to the website's own address. Vercel forwards `/api/*` to Render, so there is one origin and strict browser
security rules are possible.

## Frontend

```mermaid
flowchart TD
    App --> Landing[Landing page with the checker]
    App --> Public[Privacy, Model, Login, password reset]
    App --> Signed[Signed-in pages]
    Signed --> Check & Links & Reports & History & Insights & Account
    Landing --> Analyzer
    Check --> Analyzer
    Analyzer --> VerdictPanel[VerdictPanel: verdict, reasons, advice, disclaimer]
    Analyzer --> api[lib/api.ts: requests, waking-up banner, errors]
    Links --> api
```

## Backend

```mermaid
flowchart TD
    Req[Request] --> MW[Middleware: security headers, 64 KB body limit, access log without message text]
    MW --> RT[Routers: auth, check, lookup, reports, insights, admin]
    RT --> RL[Rate limits]
    RT --> SV[Services]
    SV --> AN[analyzer]
    AN --> CL[classifier: loads and runs the model]
    AN --> RU[rules]
    AN --> ID[identifiers: phones, UPI IDs, links, e-mails]
    ID --> UR[urls] & UP[upi] & EM[emails]
    SV --> CO[community reports] --> DB[(MongoDB)]
```

## Checking one message (data flow and API communication)

```mermaid
sequenceDiagram
    participant B as Browser
    participant V as Vercel
    participant A as API
    participant D as MongoDB
    B->>V: POST /api/check/analyze {text, sender}
    V->>A: forwards the request
    A->>A: validate (1 to 2,000 characters), rate limit
    A->>A: find phones, UPI IDs, links, e-mails
    A->>D: how many people reported these? (skipped if the database is down)
    A->>A: model probability + rules, combined into a 0-100 score
    A-->>B: verdict, status, score, reasons, highlights, advice
    Note over A,D: Nothing is stored. Only "Save to history" stores a masked copy for 90 days.
```

## NLP pipeline

```mermaid
flowchart LR
    T[Raw text] --> N[Lower-case;<br/>numbers become length buckets]
    N --> W[Word 1-2-grams<br/>TF-IDF, 12,000]
    N --> C[Character 3-5-grams<br/>TF-IDF, 20,000]
    W & C --> X[32,000 features]
    T --> E[Extract links, UPI IDs,<br/>phones, e-mails]
    T --> R[Red-flag rules<br/>with negation]
```

Stop words are kept on purpose: "do **not** share" and "share" mean opposite things. Words such as OTP, UPI, KYC, bank and
"account blocked" are ordinary features and are never removed.

## Training and evaluation

```mermaid
flowchart TD
    S[Datasets with licence, hash and version<br/>ml/data] --> SP{Fixed splits}
    SP -->|train| F[TF-IDF + logistic regression<br/>datasets weighted, calibrated in 3 folds]
    SP -->|validation| T[Choose model threshold,<br/>combiner and score cut-offs]
    F --> T
    T --> A[Model file + model card]
    SP -->|test| Q[Score once: classifier and whole system]
    A --> Q --> RES[experiments/results]
```

## From signals to a verdict

```mermaid
flowchart TD
    P[Model probability] --> CMB[Learned combiner]
    RL[Rule flags] --> CMB
    CMB --> S[Score 0-100, then community reports]
    S -->|81 or more| SC[Potential scam]
    S -->|64 to 80| SU[Needs verification]
    S -->|37 to 63| UN[Uncertain]
    S -->|below 37| LE[Likely legitimate]
    FL[Safety floor: asks for OTP/PIN,<br/>collect request, remote-access app, prize hype, blackmail] -->|at least| SU
    Q[Too short, mostly a link,<br/>or a script nobody here can read] --> UN
```

## Indian scripts and screenshots

```mermaid
flowchart TD
    PIC[Picture of a message] -->|Tesseract, inside the browser;<br/>the picture is never uploaded| TXT[Text]
    TYPED[Typed or pasted text] --> TXT
    TXT --> API[API]
    API -->|English or Hinglish| M[Model + rules, as above]
    API -->|mostly Hindi, Telugu, Tamil ... letters| WL[Word lists for scam signs<br/>+ link, UPI and phone checks]
    WL -->|enough signs| BAD[Potential scam or Needs verification]
    WL -->|few or no signs| UNC[Uncertain, never Likely legitimate]
```

## Deployment

```mermaid
flowchart LR
    PR[Pull request] --> CI[GitHub Actions:<br/>lint, tests, builds, package checks, browser tests, Docker]
    CI -->|green, then merge| MAIN[main]
    MAIN --> VB[Vercel builds the site]
    MAIN -->|only if backend/ changed| RB[Render builds the image]
```

Hosting limits and set-up steps: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).
