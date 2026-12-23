<div align="center">

# 💷 PennyProof

### A Payments Backend in Python Where Every Penny Is Accounted For

PennyProof moves money between accounts, tells other systems when it happens,
and then **proves its records match the bank's**. It is a complete backend: three
services, no frontend.

The question is not only *"did the payment go through?"*
It is *"can the system lose, duplicate or invent money when things go wrong?"*

<br />

[![CI](https://img.shields.io/github/actions/workflow/status/shivamshashank/pennyproof/ci.yml?branch=main&label=CI&logo=githubactions&style=flat-square)](https://github.com/shivamshashank/pennyproof/actions/workflows/ci.yml)
[![Last commit](https://img.shields.io/github/last-commit/shivamshashank/pennyproof?style=flat-square)](https://github.com/shivamshashank/pennyproof/commits/main)
[![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)](LICENSE)
![Status](https://img.shields.io/badge/status-in%20development-orange?style=flat-square)

<br />

![Python](https://img.shields.io/badge/Python%203.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django%205.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

<br />

**Double-entry** ledger · **idempotent** payments · **async** webhooks · **parallel** reconciliation

</div>

---

## 📌 Overview

Moving money is easy until something fails halfway. A customer clicks twice, a
server crashes, a webhook times out, or the bank's file disagrees with your
records. PennyProof is built around those cases.

- **Record.** Every payment is a balanced set of debits and credits. Entries can
  never be edited or deleted.
- **Protect.** A repeated request never moves money twice, and two payments can
  never spend the same balance.
- **Notify.** Signed webhooks tell customers' systems what happened, with
  automatic retries.
- **Reconcile.** Bank files are downloaded, matched against the ledger, and every
  difference is reported.
- **Control.** Login, roles, rate limits and an audit log cover every action.

> **Two facts about this project.**
>
> **No real money moves.** The bank is simulated, and there are no card payments.
> A real service would also need regulatory approval and security certification.
>
> **A project this small could be one service.** It is split into three to show
> clear boundaries, events and failure handling. A small team would often be
> right to start with a single application.

| | |
|---|---|
| **Services** | Ledger, webhooks and reconciliation |
| **Correctness** | Rules enforced by PostgreSQL as well as by Python |
| **Concurrency** | asyncio, threading and multiprocessing, each used where it fits |
| **Deployment** | Docker Compose |
| **Status** | In development. See [Progress](#-progress) |

---

## 🧩 Three services, three different jobs

| | 📒 Ledger | 📨 Webhooks | 🔍 Reconciliation |
|---|---|---|---|
| **Purpose** | Move and record money | Tell other systems | Check against the bank |
| **Built with** | Django REST Framework | FastAPI and asyncio | Python worker |
| **Main workload** | Database transactions | Many slow network calls | Large files and heavy matching |
| **Concurrency** | Row locks in PostgreSQL | asyncio | Threads and processes |
| **If it stops** | Payments pause | Payments continue; webhooks wait | Payments continue; checks wait |

Each service owns its own database. They share events, not tables.

---

## 🏗️ High-Level Design

```mermaid
flowchart TB
    CLIENT["👤 API client"]

    subgraph L["📒 Ledger service"]
        API["Django REST API<br/>JWT and roles"]
        CORE["Double-entry ledger<br/>locks and idempotency"]
        OUT["Outbox relay"]
    end

    REDIS[("⚡ Redis<br/>rate limits, cache<br/>event stream")]
    LDB[("🗄️ Ledger database")]

    subgraph W["📨 Webhook service"]
        CON["Event consumer"]
        SEND["Async sender<br/>signing and retries"]
    end
    WDB[("🗄️ Webhook database")]
    CUST["🏢 Customer systems"]

    subgraph R["🔍 Reconciliation service"]
        DL["Thread pool<br/>downloads files"]
        MATCH["Process pool<br/>parses and matches"]
    end
    RDB[("🗄️ Reconciliation database")]
    BANK["🏦 Simulated bank"]

    CLIENT --> API --> CORE
    API <-->|limits and cache| REDIS
    CORE -->|payment and event<br/>in one transaction| LDB
    LDB --> OUT -->|publish| REDIS
    REDIS --> CON --> SEND --> CUST
    SEND --> WDB
    REDIS -->|payment events| RDB
    BANK --> DL --> MATCH --> RDB

    classDef store fill:#d1fae5,stroke:#047857,stroke-width:2px,color:#064e3b
    classDef core fill:#fde68a,stroke:#b45309,stroke-width:3px,color:#451a03
    class LDB,WDB,RDB,REDIS store
    class CORE,SEND,MATCH core
```

**The amber boxes are the core of the project.** Each one solves a different
backend problem: safe transactions, slow networks and heavy processing.

### How a payment works

```mermaid
flowchart LR
    A["Request with<br/>Idempotency-Key"] --> B{"Key seen<br/>before?"}
    B -->|yes| C["Return the<br/>saved response"]
    B -->|no| D["Lock both accounts<br/>in a fixed order"]
    D --> E{"Enough<br/>money?"}
    E -->|no| F["Reject<br/>nothing changes"]
    E -->|yes| G["Save debit, credit<br/>balances and event"]
    G --> H["Commit<br/>all or nothing"]

    classDef good fill:#dcfce7,stroke:#15803d,color:#052e16
    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#450a0a
    class C,G,H good
    class F bad
```

### How an event reaches a customer

```mermaid
flowchart LR
    A["Event saved<br/>with payment"] --> B["Relay publishes<br/>to Redis Stream"]
    B --> C["Webhook service<br/>saves delivery"]
    C --> D["Signed request<br/>to customer"]
    D --> E{"Accepted?"}
    E -->|yes| F["Delivered"]
    E -->|no| G["Wait longer<br/>try again"]
    G --> D
    G -->|too many failures| H["Failed<br/>can be replayed"]

    classDef good fill:#dcfce7,stroke:#15803d,color:#052e16
    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#450a0a
    class F good
    class H bad
```

### How records are checked against the bank

```mermaid
flowchart LR
    A["Bank files listed"] --> B["Threads download<br/>several at once"]
    B --> C["Files split<br/>into parts"]
    C --> D["Processes parse<br/>and match in parallel"]
    D --> E["Matched"]
    D --> F["Missing in bank"]
    D --> G["Missing in ledger"]
    D --> H["Amount differs"]

    classDef core fill:#fde68a,stroke:#b45309,color:#451a03
    classDef good fill:#dcfce7,stroke:#15803d,color:#052e16
    classDef bad fill:#fee2e2,stroke:#b91c1c,color:#450a0a
    class B,D core
    class E good
    class F,G,H bad
```

### Key design decisions

| Decision | Reason |
|---|---|
| Money is stored as whole pence, never as a float | Floats cannot represent every amount exactly |
| The database also enforces the money rules | A bug in Python cannot create an unbalanced payment |
| Accounts are always locked in the same order | Two opposite transfers cannot deadlock each other |
| Events are saved in the same transaction as the payment | A crash cannot leave a payment without its event |
| Events may arrive twice, and consumers handle it | Exactly-once delivery between systems cannot be guaranteed |
| Redis never holds the only copy of important data | Losing Redis cannot lose money or events |

---

## 🧵 Concurrency Model

| Tool | Used for | Why it fits |
|---|---|---|
| 🔄 **asyncio** | Sending webhooks | One thread can wait on hundreds of slow servers |
| 🧵 **Threading** | Downloading bank files | A small number of blocking downloads can overlap |
| ⚙️ **Multiprocessing** | Parsing and matching files | Heavy Python work can use every CPU core |
| 🔒 **Row locks** | Changing balances | PostgreSQL protects money across all servers |

---

## 🧰 Backend Concepts

| Concept | How PennyProof uses it |
|---|---|
| **ACID transactions** | A payment is saved completely or not at all |
| **Idempotency** | The same key returns the same result, even after a timeout |
| **Transactional outbox** | Payments and events cannot drift apart |
| **Rate limiting** | A token bucket in Redis, shared by every API server |
| **Caching** | Finished monthly statements, because they no longer change |
| **Retries and backoff** | Failed webhooks wait longer each time, with random variation |
| **Webhook signatures** | Customers can check that a message is genuine and recent |
| **Role-based access** | Customers, support staff and administrators have different rights |
| **Audit log** | Records who did what, and when |
| **Structured logs** | One request ID follows a payment through all services |

---

## 📊 Measurements

> **Nothing has been measured yet.** Each row will be filled from a repeatable
> test, with the machine and commit recorded.

| # | Engineering question | How it is measured | Answer |
|---|---|---|---|
| **Q1** | How many payments per second, and how quickly? | Load test: rate, p50, p95 and p99 | Not measured yet |
| **Q2** | What happens when everyone pays the same account? | Load test on one busy account | Not measured yet |
| **Q3** | How much faster is async webhook delivery? | 1,000 slow deliveries, one by one and async | Not measured yet |
| **Q4** | Do threads speed up downloads? | 1, 4 and 8 threads | Not measured yet |
| **Q5** | Do processes speed up matching? | 1, 2, 4 and N processes, compared with threads | Not measured yet |
| **Q6** | How much does the statement cache save? | Response time with and without it | Not measured yet |

---

## ⚡ Quick Start

> These commands describe the finished setup. They work once the matching phase
> in [Progress](#-progress) is complete.

```bash
git clone https://github.com/shivamshashank/pennyproof.git
cd pennyproof
cp .env.example .env

docker compose up -d
docker compose exec ledger python manage.py migrate
docker compose exec ledger python manage.py seed_demo
```

Send a payment of £25.00:

```bash
curl -X POST http://localhost:8000/api/v1/transfers/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Idempotency-Key: 5f0c6a1e-9d0b-4c55-8a3f-2f1f7f6f9a10" \
  -H "Content-Type: application/json" \
  -d '{"from_account": 1, "to_account": 2, "amount": 2500, "currency": "GBP"}'
```

Send it again with the same key, and no extra money moves.

---

## 🔌 API

**Ledger service:** `/api/v1`

| Method | Route | Purpose |
|---|---|---|
| `POST` | `/auth/token/` | Log in |
| `POST` | `/accounts/` | Open an account |
| `GET` | `/accounts/{id}/` | Account details and balance |
| `GET` | `/accounts/{id}/entries/` | Account history |
| `GET` | `/accounts/{id}/statements/{month}/` | Monthly statement |
| `POST` | `/deposits/` | Add money from the simulated bank |
| `POST` | `/transfers/` | Move money between accounts |
| `POST` | `/withdrawals/` | Send money to the simulated bank |
| `POST` | `/transactions/{id}/reverse/` | Reverse a payment |
| `GET` | `/health/` | Service and database status |

**Webhook service:** `/api/v1`

| Method | Route | Purpose |
|---|---|---|
| `POST` | `/endpoints/` | Register a URL to receive events |
| `GET` | `/deliveries/` | Delivery history |
| `POST` | `/deliveries/{id}/replay/` | Send a failed event again |

---

## 📂 Repository Structure

```text
services/
  ledger/            Django: accounts, payments, outbox, users, audit log
  webhooks/          FastAPI: endpoints, event consumer, async sender
  reconciliation/    Python worker: downloads, parsing, matching, reports
tools/
  fake_bank/         Produces bank files, including deliberate errors
  webhook_receiver/  Test receiver that can be slow or fail
benchmarks/          Repeatable load and concurrency tests
tests/end_to_end/    Tests across all three services
docker-compose.yml   Services, PostgreSQL and Redis
```

---

## 🛡️ Correctness Controls

| Risk | Control |
|---|---|
| Money created or lost | Debits and credits must add up to zero, checked by PostgreSQL |
| Balance falls below zero | Database constraint on customer accounts |
| Payment history changed later | Database blocks edits and deletes; mistakes need a reversal |
| Customer clicks twice | Unique idempotency key for each user |
| Two payments spend the same money | Row locks, tested with many payments at once |
| Crash between payment and event | Transactional outbox |
| Event received twice | Consumers remember event IDs |
| Fake webhook sent to a customer | Signature and timestamp |
| Webhook aimed at an internal system | Private network addresses are blocked |
| Ledger disagrees with the bank | Daily reconciliation report |

---

## 🧪 Testing

| Type | Covers |
|---|---|
| **Unit** | Money rules, signatures, retry timing and matching |
| **Property-based** | Random payments never change the total amount of money |
| **Integration** | Real PostgreSQL and Redis, including constraints and permissions |
| **Concurrency** | Many simultaneous payments, duplicate keys and opposite transfers |
| **Failure** | Services stopped at the worst moment |
| **End-to-end** | A payment through all three services |

GitHub Actions runs Ruff, mypy and the tests on every push.

---

## 🧭 Progress

| Phase | Focus | Status |
|---|---|---|
| 1 | Project setup, Docker and CI | ⬜ |
| 2 | Django API, login and roles | ⬜ |
| 3 | Ledger, transactions and idempotency | ⬜ |
| 4 | Redis rate limiting and caching | ⬜ |
| 5 | Outbox and event stream | ⬜ |
| 6 | Async webhook service | ⬜ |
| 7 | Reconciliation with threads and processes | ⬜ |
| 8 | Security, audit log and full system test | ⬜ |
| 9 | Load testing and performance | ⬜ |
| 10 | Failure testing, documentation and release | ⬜ |

---

## 🚧 Known Limitations

| Limitation | Consequence |
|---|---|
| **Simulated bank** | No real payment network, card data or settlement rules |
| **No currency exchange** | Both accounts in a payment must use the same currency |
| **One PostgreSQL server** | Databases are separate, but share a server in development |
| **Webhooks can arrive twice or out of order** | Receivers must check the event ID and time |
| **Not certified for real money** | For learning and demonstration only |

---

## 📄 License

MIT. See [`LICENSE`](LICENSE).

## 👤 Author

**Shivam Shashank**, Python Backend Engineer. MSc Computer Science, University of Birmingham.

- 🌐 Portfolio: [shivam-shashank.me](https://www.shivam-shashank.me/)
- 💼 LinkedIn: [shivam-shashank-2b5766217](https://www.linkedin.com/in/shivam-shashank-2b5766217/)
- 📧 Email: [shivamkumar872000@gmail.com](mailto:shivamkumar872000@gmail.com)
- 🐙 GitHub: [shivamshashank](https://github.com/shivamshashank)
