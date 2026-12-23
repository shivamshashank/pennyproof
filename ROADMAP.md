# 🗺️ PennyProof Roadmap

**10 phases · 18 working days · 22 December 2026 to 9 January 2027**

| Phase | Focus | Main skills | Days | Dates |
|---|---|---|---|---|
| [1](#phase-1-project-setup) | Project setup | Python tooling, Docker, CI | 1 | 22 Dec |
| [2](#phase-2-django-api-login-and-roles) | Django API | Django, DRF, JWT, roles | 2–3 | 23–24 Dec |
| | *Rest day* | | | 25 Dec |
| [3](#phase-3-the-ledger) | The ledger | PostgreSQL, transactions, locking | 4–5 | 26–27 Dec |
| [4](#phase-4-redis) | Redis | Rate limiting, caching | 6 | 28 Dec |
| [5](#phase-5-events-between-services) | Events | Outbox, Redis Streams, microservices | 7 | 29 Dec |
| [6](#phase-6-webhook-service) | Webhooks | FastAPI, asyncio | 8–9 | 30–31 Dec |
| [7](#phase-7-reconciliation-service) | Reconciliation | Threading, multiprocessing | 10–11 | 1–2 Jan |
| [8](#phase-8-security-and-full-system) | Full system | Security, logging, end-to-end tests | 12 | 3 Jan |
| [9](#phase-9-performance) | Performance | Load testing, profiling, SQL tuning | 13–15 | 4–6 Jan |
| [10](#phase-10-failure-tests-and-release) | Release | Failure testing, documentation | 16–18 | 7–9 Jan |

## How to use this plan

| Time | Days 1–12 (about 9 hours) | Days 13–18 (about 4 hours) |
|---|---|---|
| Learn the concept | 2 hours | 30 minutes |
| Build | 5 hours | 2.5 hours |
| Test, commit and write notes | 1 hour | 30 minutes |
| Coding problem | 1 hour | 30 minutes |

**Rules**

1. A day is finished only when everything under **Done when** is true.
2. Write the code marked ✍️ yourself. Use AI to explain and review it, not to write it.
3. Commit small, working changes every day.
4. Answer the **Explain** questions out loud, without notes.
5. If you are a day behind, use the [cut list](#if-you-fall-behind). Do not skip tests.

---

## Phase 1: Project setup

**Branch:** `feature/project-setup`

### Day 1 · Tuesday 22 December

**Learn:** virtual environments, `pyproject.toml`, type hints, Docker images, volumes and health checks.

**Build**
- [ ] Create the GitHub repo with the README, MIT `LICENSE`, `.gitignore` and `.env.example`
- [ ] Set up Python 3.13 and dependencies with `uv`
- [ ] Start the Django project in `services/ledger/`, with settings read from environment variables
- [ ] Write `docker-compose.yml` with `ledger`, `postgres` and `redis`, including health checks
- [ ] Add a `/api/v1/health/` endpoint that checks the database
- [ ] Configure Ruff, mypy, pytest and pre-commit
- [ ] Add a GitHub Actions workflow with PostgreSQL and Redis

**Done when**
- [ ] `docker compose up` works from a clean clone
- [ ] The health endpoint has a passing test
- [ ] CI is green

**Explain:** What is the difference between an image and a container? Why should secrets never be in Git?

---

## Phase 2: Django API, login and roles

**Branch:** `feature/django-api`

### Day 2 · Wednesday 23 December: models and ORM

**Learn:** the request cycle, models, migrations, lazy QuerySets, the N+1 problem, `select_related` and `prefetch_related`.

**Build**
- [ ] Create a custom user model before the first migration
- [ ] Add three roles: customer, support and administrator
- [ ] Create the `Account` model with owner, currency, status and balance in pence
- [ ] Register users and accounts in the admin, with the balance read-only
- [ ] Write a `seed_demo` command that adds sample users and accounts
- [ ] ✍️ Practise 10 ORM queries and read the SQL for each

**Done when**
- [ ] Migrations run on an empty database
- [ ] A test proves that an invalid currency or status is rejected

**Explain:** When does a QuerySet reach the database? How do you find and fix an N+1 query?

### Day 3 · Thursday 24 December: REST API and permissions

**Learn:** serializers, viewsets, JWT access and refresh tokens, object-level permissions and pagination.

**Build**
- [ ] Add Django REST Framework and JWT login
- [ ] Build endpoints to open, list and view accounts
- [ ] ✍️ Write permissions so customers see only their own accounts
- [ ] Add cursor pagination and one consistent error format
- [ ] Generate OpenAPI documentation

**Done when**
- [ ] Tests cover no token, expired token, wrong role and another user's account
- [ ] You can log in and open an account with `curl`

**Explain:** What is the difference between authentication and authorisation? Why should another user's account return `404` instead of `403`?

### Friday 25 December: rest

---

## Phase 3: The ledger

**Branch:** `feature/ledger`

### Day 4 · Saturday 26 December: double-entry payments

**Learn:** debits and credits, ACID, `transaction.atomic()`, database constraints and triggers.

**Build**
- [ ] Create the `Transaction` and `Entry` models
- [ ] ✍️ Write one service function that saves all entries and balances together
- [ ] Add deposits, transfers, withdrawals and reversals
- [ ] Use a system account as the other side of deposits and withdrawals
- [ ] ✍️ Add database rules: entries add up to zero, customer balances stay above zero, and entries cannot be changed
- [ ] Keep business logic in services, not in views

**Done when**
- [ ] The database itself rejects an unbalanced payment, an overdraft and an edited entry
- [ ] A property-based test makes hundreds of random payments, and the total stays zero
- [ ] Every balance equals the sum of its entries

**Explain:** Why store pence instead of a float? Why enforce rules in the database as well as in Python?

### Day 5 · Sunday 27 December: concurrency and idempotency

**Learn:** race conditions, isolation levels, `SELECT ... FOR UPDATE`, deadlocks and idempotency.

**Build**
- [ ] First, write a test that shows a race condition without locking
- [ ] ✍️ Lock both accounts in a fixed order before checking the balance
- [ ] ✍️ Add the `Idempotency-Key` header, unique for each user
- [ ] Return the saved response when the same request is repeated
- [ ] Return an error when a key is reused with different details
- [ ] Set a lock timeout and return a clear message

**Done when**
- [ ] 50 simultaneous payments never overspend an account
- [ ] Opposite transfers between two accounts never deadlock
- [ ] 20 simultaneous requests with one key create one payment

**Explain:** What happens if two requests arrive at the same moment? How does locking in a fixed order prevent deadlocks?

---

## Phase 4: Redis

**Branch:** `feature/redis`

### Day 6 · Monday 28 December: rate limiting and caching

**Learn:** Redis data types, expiry, atomic Lua scripts, token buckets, cache-aside and cache invalidation.

**Build**
- [ ] ✍️ Write a token bucket as a Lua script
- [ ] Apply different limits to login, payments and reading data
- [ ] Return `429` with a `Retry-After` header
- [ ] Build monthly statements using SQL window functions
- [ ] ✍️ Cache statements for finished months only
- [ ] Decide what each endpoint does if Redis is unavailable, and write it down

**Done when**
- [ ] The limit holds when many requests arrive together
- [ ] Payments remain correct when Redis is stopped
- [ ] Tests cover a cache hit, a miss and the current month

**Explain:** Why must the rate-limit check be atomic? Why should you never approve a payment using a cached balance?

---

## Phase 5: Events between services

**Branch:** `feature/events`

### Day 7 · Tuesday 29 December: outbox and Redis Streams

**Learn:** service boundaries, the dual-write problem, transactional outbox, consumer groups and at-least-once delivery.

**Build**
- [ ] ✍️ Save an event in the same transaction as each payment
- [ ] ✍️ Write a relay that publishes unsent events to a Redis Stream
- [ ] Use `SKIP LOCKED` so that two relays can run safely
- [ ] Give each event an ID, type, version and time
- [ ] Write a small shared consumer that acknowledges only after saving
- [ ] Recover messages left behind by a crashed consumer

**Done when**
- [ ] Stopping the relay between publishing and marking an event loses nothing
- [ ] A duplicated event has no extra effect
- [ ] Payments still work while Redis is stopped, and events are sent when it returns

**Explain:** Why not publish the event straight after saving the payment? What does at-least-once mean?

---

## Phase 6: Webhook service

**Branch:** `feature/webhooks`

### Day 8 · Wednesday 30 December: FastAPI and asyncio

**Learn:** the event loop, coroutines, tasks, `TaskGroup`, semaphores, timeouts, cancellation and what blocks the loop.

**Build**
- [ ] Create the FastAPI service with its own database and migrations
- [ ] Add endpoints to register a URL and view deliveries
- [ ] Consume payment events and save one delivery for each registered URL
- [ ] ✍️ Send many webhooks at once with an async HTTP client
- [ ] ✍️ Limit total requests and requests to each customer
- [ ] Add a test receiver that can be slow, fail or never reply

**Done when**
- [ ] One slow customer does not delay the others
- [ ] The service stops cleanly without losing deliveries

**Explain:** Why is async a good fit here? What happens if you run blocking code in a coroutine?

### Day 9 · Thursday 31 December: retries and security

**Learn:** exponential backoff, jitter, HMAC signatures, replay attacks and server-side request forgery.

**Build**
- [ ] ✍️ Retry temporary failures with growing, random delays
- [ ] Do not retry errors that can never succeed
- [ ] Mark a delivery as failed after eight attempts, and allow it to be replayed
- [ ] ✍️ Sign each webhook with the time and message body
- [ ] Block private and internal network addresses, including after redirects
- [ ] Check the service token on every endpoint

**Done when**
- [ ] Retries continue after the service restarts
- [ ] The test receiver rejects changed and old messages
- [ ] A webhook to an internal address is refused

**Explain:** Why add random variation to retry delays? How does a customer know that a webhook is genuine?

---

## Phase 7: Reconciliation service

**Branch:** `feature/reconciliation`

### Day 10 · Friday 1 January: downloads with threads

**Learn:** threads, the GIL, race conditions, locks, `ThreadPoolExecutor` and streaming files.

**Build**
- [ ] Build the fake bank, which produces daily CSV files with some deliberate errors
- [ ] Save payment events into the reconciliation database
- [ ] ✍️ Download several files at once with a thread pool
- [ ] Stream files to disk instead of loading them into memory
- [ ] Check file size and checksum, and retry failed downloads
- [ ] Never process the same file twice

**Done when**
- [ ] A broken download is detected and retried
- [ ] Memory use stays steady for a large file
- [ ] You have a first timing for 1, 4 and 8 threads

**Explain:** If Python has a GIL, why do threads help with downloads? Why do you still need locks?

### Day 11 · Saturday 2 January: matching with processes

**Learn:** processes, `spawn`, pickling, process pools, chunk size and hash partitioning.

**Build**
- [ ] Generate a file with one million rows
- [ ] ✍️ Split bank and ledger rows so that matching references go to the same process
- [ ] ✍️ Match by reference and amount in a process pool
- [ ] Report matched, missing in bank, missing in ledger, different amount and duplicate
- [ ] Save bad rows separately instead of stopping the whole file
- [ ] Use a new database connection in each process

**Done when**
- [ ] Every deliberate error in the bank file is found
- [ ] Results are the same with 1, 2 and 4 processes
- [ ] A bad row does not stop the job

**Explain:** Why use processes here instead of threads? When does adding processes make things slower?

---

## Phase 8: Security and full system

**Branch:** `feature/system-hardening`

### Day 12 · Sunday 3 January

**Learn:** audit logs, structured logging, request IDs, least privilege and end-to-end testing.

**Build**
- [ ] Record important actions in an audit log
- [ ] Write logs as JSON, without passwords, tokens or keys
- [ ] ✍️ Pass one request ID through all three services
- [ ] Give each service its own database user and minimum access
- [ ] Add every service to Docker Compose
- [ ] Write one test that covers a payment, its webhook and its bank match

**Done when**
- [ ] One command starts the full system
- [ ] One request ID finds a payment in every service's logs
- [ ] The end-to-end test passes in CI

**Explain:** How would you investigate a customer who says a payment is missing?

🎯 **Checkpoint:** the project now works from start to finish.

---

## Phase 9: Performance

**Branch:** `perf/benchmarks`

### Day 13 · Monday 4 January: load testing

**Learn:** throughput, percentiles, connection pools and fair load tests.

**Build**
- [ ] Write a Locust test with reads and payments
- [ ] Record payments per second, p50, p95, p99 and errors
- [ ] Repeat with one very busy account
- [ ] Check that all money still adds up after each test

**Done when**
- [ ] One command repeats the test, and results are similar each time

**Explain:** Why report p99 instead of only the average? Why does one busy account slow everything down?

### Day 14 · Tuesday 5 January: improve one slow part

**Learn:** `EXPLAIN (ANALYZE, BUFFERS)`, composite indexes, `cProfile` and `py-spy`.

**Build**
- [ ] Load one million entries and find the slowest query
- [ ] ✍️ Improve it with a better index or query
- [ ] Profile one payment request and remove unnecessary work
- [ ] Repeat the load test and undo changes that do not help

**Done when**
- [ ] You have an honest before and after result, with both query plans saved
- [ ] All correctness tests still pass

**Explain:** How did you choose what to improve? What does an extra index cost?

### Day 15 · Wednesday 6 January: compare concurrency tools

**Learn:** CPU-bound and I/O-bound work, and Amdahl's law.

**Build**
- [ ] ✍️ Send 1,000 slow webhooks one by one, then with asyncio
- [ ] ✍️ Match one large file with one process, threads and several processes
- [ ] Measure statements with and without the cache
- [ ] Add one chart and the results to the README

**Done when**
- [ ] The measurement table contains only numbers you measured
- [ ] You can explain any result that surprised you

**Explain:** How do you choose between asyncio, threads and processes?

---

## Phase 10: Failure tests and release

**Branch:** `release/v1.0.0`

### Day 16 · Thursday 7 January: try to break it

**Learn:** integration tests, fixtures and fault injection.

**Build**
- [ ] Stop PostgreSQL, Redis and each service during payments
- [ ] Stop the webhook and reconciliation workers halfway through a job
- [ ] Test wrong roles, invalid input and reused tokens
- [ ] Remove tests that only check their own mocks

**Done when**
- [ ] No test creates, loses or duplicates money
- [ ] Every row under **Correctness Controls** in the README has a test

**Explain:** What was the most useful bug your tests found?

### Day 17 · Friday 8 January: documentation and safety

**Build**
- [ ] Update the README so that every statement is true today
- [ ] Add API examples and one reconciliation report
- [ ] Update the progress table and limitations
- [ ] Scan for secrets, turn debug mode off by default and check dependencies

**Done when**
- [ ] No statement or number in the README is a guess

### Day 18 · Saturday 9 January: release

**Build**
- [ ] Clone the repo into a new folder and follow your own instructions
- [ ] Fix anything that fails or is unclear
- [ ] Change the README status and publish version `v1.0.0`
- [ ] Record a two-minute demo using only the terminal
- [ ] Practise explaining the project in two minutes, then in ten

**Done when**
- [ ] A clean clone works by following the README alone
- [ ] CI is green on the release

---

## If you fall behind

Cut from the top of this list first:

1. OpenAPI documentation and demo video
2. Withdrawals
3. Statement caching
4. Replaying failed webhooks through the API
5. Per-customer webhook limits

**Never cut:** the database money rules, locking, idempotency, the outbox, the concurrency tests or honest measurements.

## Daily log

| Day | Finished | Hardest part | What I learned |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
