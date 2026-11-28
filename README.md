<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/hero.svg">
  <img src="./assets/light/hero.svg" alt="Darsh Soam, Cloud and DevOps engineering">
</picture>

I’m studying Computer Science and Engineering at MIET in Meerut, graduating in 2028. I build Python services and study what happens when the infrastructure beneath them fails.

[Portfolio](https://darshsoam.vercel.app/) · [Selected work](#selected-work) · [Contact](#contact)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/reliability.svg">
  <img src="./assets/light/reliability.svg" alt="Animated request path in FailureLab: order API, PostgreSQL outbox, relay, RabbitMQ, worker, then a Toxiproxy fault in front of the inventory service, with bounded retries and a circuit breaker moving from closed to open to half-open and back to closed">
</picture>

In FailureLab, I can interrupt an inventory request and follow the order through the queue. I watch latency during the fault, then check whether the worker can finish the reservation after the connection returns.

## Technology stack

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/stack.svg">
  <img src="./assets/light/stack.svg" alt="Technology stack as a request path: cloud and provisioning (learning), delivery, services and data, reliability">
</picture>

<details>
<summary>Text version</summary>

- **Cloud and provisioning** (learning) — AWS, Terraform, Kubernetes, Linux, Bash
- **Delivery** — Docker, Docker Compose, GitHub Actions
- **Services and data** — Python, FastAPI, PostgreSQL, pgvector, Supabase, RabbitMQ, React, TypeScript, Vite, Tailwind CSS
- **Reliability** — transactional outbox, idempotent reservations, bounded retries, circuit breaker, SLO watchdog, readiness checks

</details>

## Selected work

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/work-header.svg">
  <img src="./assets/light/work-header.svg" alt="Selected work: reliability, commerce, retrieval and ledgers">
</picture>

<a href="https://github.com/darshsoam07/FailureLab">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/tile-failurelab.svg">
  <img src="./assets/light/tile-failurelab.svg" alt="FailureLab: open the repository" width="49%">
</picture>
</a>
<a href="https://github.com/darshsoam07/ShopPilot">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/tile-shoppilot.svg">
  <img src="./assets/light/tile-shoppilot.svg" alt="ShopPilot: open the repository" width="49%">
</picture>
</a>
<a href="https://github.com/darshsoam07/QueryVault-Project">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/tile-queryvault.svg">
  <img src="./assets/light/tile-queryvault.svg" alt="QueryVault: open the repository" width="49%">
</picture>
</a>
<a href="https://github.com/darshsoam07/Expense-Tracker-with-Insights">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/tile-ledgerops.svg">
  <img src="./assets/light/tile-ledgerops.svg" alt="LedgerOps: open the repository" width="49%">
</picture>
</a>

<details>
<summary>What is inside each repository</summary>

| Project | Inside the repository |
| --- | --- |
| [FailureLab](https://github.com/darshsoam07/FailureLab) | A FastAPI service commits each order and its outbox event in one PostgreSQL transaction. A relay publishes to RabbitMQ, and a worker reserves inventory through Toxiproxy with bounded retries (max 3 attempts, 1.5s deadline, exponential backoff with jitter) and a circuit breaker (CLOSED, OPEN, HALF_OPEN). An SLO watchdog aborts the experiment after error-rate or P95 breaches persist for three consecutive snapshots. Delivery is at-least-once, so idempotent reservations handle redelivery. |
| [ShopPilot](https://github.com/darshsoam07/ShopPilot) | A modular monolith: a React and TypeScript storefront, FastAPI routers and services, and SQLAlchemy with Alembic over PostgreSQL. Checkout deducts stock atomically and creates a demo order without taking payment. Recommendations are deterministic catalogue queries, and cloud deployment is still planned. |
| [QueryVault](https://github.com/darshsoam07/QueryVault-Project) | A reader selects documents, asks a question, and opens the passage behind the answer. Supabase provides auth and storage, PostgreSQL combines full-text and pgvector search, and row-level policies isolate tenants. An ingestion worker runs inside the Node application process. |
| [LedgerOps](https://github.com/darshsoam07/Expense-Tracker-with-Insights) | A FastAPI and PostgreSQL 17 modular monolith behind a React and TypeScript console. It covers a double-entry ledger, transfers, approvals, simulated payment rails, settlement and reconciliation, and operational exceptions. It simulates payment rails and is not a real payment processor. |

</details>

### Recent work

<!-- recent-work:start -->
| Project | Latest commit | Date |
| --- | --- | --- |
| [FailureLab](https://github.com/darshsoam07/FailureLab) | [Ui elements added](https://github.com/darshsoam07/FailureLab/commit/24ca1bb) | 2026-11-16 |
| [ShopPilot](https://github.com/darshsoam07/ShopPilot) | [fix(ui): align legacy footer, mobile address actions, and configurable test channel](https://github.com/darshsoam07/ShopPilot/commit/e8d3650) | 2026-11-26 |
| [QueryVault](https://github.com/darshsoam07/QueryVault-Project) | [perf: preload chat chunks on auth and eliminate post-signin loading flash](https://github.com/darshsoam07/QueryVault-Project/commit/72aa4df) | 2026-11-24 |
| [LedgerOps](https://github.com/darshsoam07/Expense-Tracker-with-Insights) | [PR 7e: Add customer-scoped operational exceptions and investigation workspace](https://github.com/darshsoam07/Expense-Tracker-with-Insights/commit/82396cf) | 2026-11-22 |
<!-- recent-work:end -->

## Contact

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/contact.svg">
  <img src="./assets/light/contact.svg" alt="Get in touch with Darsh Soam in Meerut, India">
</picture>

I’m looking for internships and entry-level roles in cloud, DevOps, platform engineering, and site reliability.

<a href="mailto:darshsoam2006@gmail.com">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/btn-email.svg">
  <img src="./assets/light/btn-email.svg" alt="Email Darsh">
</picture>
</a>
<a href="https://www.linkedin.com/in/darsh-soam-42a605324/">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/btn-linkedin.svg">
  <img src="./assets/light/btn-linkedin.svg" alt="LinkedIn profile">
</picture>
</a>
<a href="https://github.com/darshsoam07">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/btn-github.svg">
  <img src="./assets/light/btn-github.svg" alt="GitHub profile">
</picture>
</a>
