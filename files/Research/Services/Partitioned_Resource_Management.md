# Fusion: Partitioned Resource Management for Advanced Services

**Status:** Proposed architecture\
**Scope:** Advanced services handling very high transaction volumes or
heavily contended shared resources\
**Working name:** Partitioned Resource Management (PRM)

------------------------------------------------------------------------

## 1. Purpose

Partitioned Resource Management is an optional concurrency and
resource-management mechanism for advanced Fusion services.

It is intended for workloads where many threads or concurrent requests
need to update the same logical resource, such as:

-   A bank or customer account balance.
-   Customer inventory or warehouse stock.
-   Manufacturing material quantities.
-   Booking capacity or seat availability.
-   Compute, storage, or other limited resource quotas.

The central idea is to avoid making every operation compete for one
heavily shared variable.

Instead, a central resource owner allocates independent portions of a
resource to worker services. Each worker processes operations against
its own allocation. The central owner is involved when resources need to
be allocated, replenished, reclaimed, or reconciled.

**PRM is an advanced optimisation and coordination mechanism, not the
default way Fusion variables or services should work.** Ordinary
services should remain simple unless profiling or workload requirements
justify partitioning.

## 2. Core concept

A central resource is divided into:

1.  **Central unallocated resources** --- resources that remain under
    the central owner's control and can be allocated.
2.  **Worker allocations** --- portions assigned to independent workers.
3.  **Consumed or transferred resources** --- resources used by
    completed operations, where applicable.

Each worker owns and manages its allocation locally. It does not need to
access the central resource for every operation.

For a quantity-based resource, the fundamental accounting invariant is:

``` text
Total resource
    = Central unallocated resource
    + Sum of active worker allocations
    + Consumed/transferred resource, where tracked in the same accounting scope
```

The exact accounting equation depends on the resource's semantics. For
an account balance, deposits and withdrawals change the total. For
inventory, stock may be received, sold, damaged, or adjusted. The
implementation must define these movements explicitly rather than
assuming every resource behaves like money.

## 3. Example: one high-volume account

Assume a customer account has R1,000,000 available.

The central account service allocates R20,000 to each of several worker
services.

``` text
                  CENTRAL ACCOUNT
                    R1,000,000
                         |
             Allocate independent portions
                         |
          +--------------+--------------+
          |              |              |
       Worker 1       Worker 2       Worker 3
       R20,000        R20,000        R20,000
          |              |              |
      Payments        Payments        Payments
      Deposits        Deposits        Deposits
      Withdrawals     Withdrawals     Withdrawals
```

Each worker processes its own transactions against its local balance. A
transaction handled by Worker 1 does not need to lock or update the
central account balance.

For example, Worker 1 starts with R20,000:

  Operation               Change   Worker balance
  -------------------- --------- ----------------
  Initial allocation         ---          R20,000
  Customer payment       +R5,000          R25,000
  Supplier payment       -R3,000          R22,000
  Customer payment       +R2,000          R24,000
  Business expense       -R4,000          R20,000
  Customer payment       +R1,000          R21,000

The worker can process these operations locally, subject to its own
concurrency controls and transaction rules.

The figures above are illustrative. A production account system must
also maintain a durable transaction ledger and define how incoming
deposits, outgoing payments, fees, reversals, and pending transactions
affect available and posted balances.

## 4. Resource ownership and accounting

An allocation is not merely a cached copy of the central balance. It is
a transfer of authority to use a defined portion of the resource.

For example:

  Resource location                     Amount
  ----------------------------- --------------
  Central unallocated balance          R40,000
  Worker 1 allocation                  R20,000
  Worker 2 allocation                  R20,000
  Worker 3 allocation                  R20,000
  **Total controlled funds**      **R100,000**

The central owner must recognise that R60,000 is already allocated. It
must not allocate those same funds again.

A worker must not spend more than its authorised allocation, unless it
has successfully obtained additional resources.

The central owner must not treat worker allocations as immediately
available for its own withdrawals. It must first reclaim or reserve
resources through a defined coordination process.

### 4.1 Allocation invariants

The runtime and service implementation must preserve these rules:

-   Every allocation has one identifiable owner.
-   The same resource units cannot be allocated to multiple workers.
-   Allocation and deallocation operations are atomic.
-   A worker cannot spend beyond its available allocation.
-   A central operation cannot spend resources that are currently
    allocated to workers.
-   All resource movements must be traceable.
-   Reconciliation must be able to account for the central balance,
    worker allocations, and completed resource movements.
-   Rounding, precision, and unit rules must be defined for the resource
    type.

For financial values, use an exact decimal or integer minor-unit
representation. Do not use binary floating-point for currency
accounting.

## 5. Allocation policies

PRM should support configurable policies. The runtime should not assume
that every worker always receives the same amount or uses the same
replenishment rules.

### 5.1 Fixed allocation

A worker receives a defined amount and retains that allocation until an
explicit settlement or reallocation.

Example:

``` text
Worker allocation: R20,000
Replenishment:      Disabled
Settlement:         End of processing period
```

Useful when workloads and resource requirements are predictable.

### 5.2 Dynamic allocation

A worker requests additional resources or returns excess resources when
configured thresholds are reached.

Example:

  Condition                 Possible action
  ------------------------- --------------------------------------------
  Balance reaches R5,000    Request replenishment
  Balance reaches R2,000    Restrict selected outgoing operations
  Balance reaches R0        Reject or queue operations requiring funds
  Balance exceeds R25,000   Return excess to central owner

Thresholds are policy examples, not universal defaults. The correct
values depend on transaction sizes, workload, risk, and the cost of
central coordination.

### 5.3 Hybrid allocation

A worker starts with a configured allocation and can subsequently
request more or return excess.

Example:

``` text
Initial allocation: R20,000
Minimum threshold:  R2,000
Target replenishment: R20,000
Maximum allocation: R25,000
```

Hybrid allocation is a useful starting policy because it combines
predictable initial capacity with flexibility.

### 5.4 Configurable allocation dimensions

Potential policy settings include:

-   Initial allocation.
-   Minimum allocation.
-   Maximum allocation.
-   Replenishment threshold.
-   Replenishment target or amount.
-   Excess-return threshold.
-   Allocation expiry or lease duration.
-   Settlement interval.
-   Priority for allocation requests.
-   Behaviour when central resources are unavailable.
-   Behaviour when a worker reaches its limit.

These should be configurable per resource pool or worker group.

## 6. Replenishment and settlement

Reconciliation does not have to happen only at the end of the day.

A worker may replenish or return resources when a threshold is reached,
on a schedule, or when an operation requires more resources.

A typical replenishment sequence is:

1.  Worker detects that its available allocation is below its configured
    threshold.
2.  Worker submits an allocation request to the central owner.
3.  Central owner atomically checks its unallocated resources.
4.  Central owner reserves and assigns the requested amount.
5.  Worker confirms receipt and updates its local allocation.
6.  The allocation movement is recorded for audit and recovery.

If the central owner cannot provide the requested amount, the worker
follows its configured policy: reject the operation, queue it, retry
later, or use an explicitly permitted alternative.

Settlement can return unused resources, apply adjustments, and reconcile
completed operations. A settlement must not erase transaction history or
silently reset a balance.

## 7. Large withdrawals and central operations

Some operations may be too large for an individual worker allocation.

For example:

-   Main account has R40,000 unallocated.
-   Workers collectively hold R60,000.
-   A withdrawal of R50,000 is requested.

The central owner cannot simply approve the withdrawal based on the
total account value. It must obtain the additional R10,000 from worker
allocations, or use another explicitly authorised source.

A coordinated withdrawal could work as follows:

1.  Central owner creates a withdrawal request with a unique transaction
    ID.
2.  It determines how much additional resource is required.
3.  It requests workers to reserve or return suitable available amounts.
4.  Workers atomically reserve the requested amounts so they cannot
    spend them elsewhere.
5.  Central owner confirms that the required amount is secured.
6.  The withdrawal is committed.
7.  Worker allocations and central balances are updated consistently.
8.  If the operation fails before commit, reservations are released or
    recovered.

This is a coordinated multi-owner operation. It is more complex than a
normal worker-local transaction and should be used only when necessary.

## 8. Concurrency inside each worker

Partitioning reduces contention on the central resource, but it does not
automatically make a worker's own state thread-safe.

If multiple threads can call the same worker simultaneously, the worker
must still protect its local allocation.

For example, two concurrent withdrawals must not both read R5,000 and
each approve a withdrawal of R4,000.

A worker may use:

-   Sequential message processing.
-   A mutex or exclusive service operation.
-   Atomic operations for suitable simple updates.
-   A local transaction for multi-variable changes.

The appropriate mechanism is an implementation choice for the Fusion
runtime and service policy.

A useful design is to let a worker process independent requests
concurrently where safe, while serialising or transactionally protecting
operations that modify the same resource state.

## 9. Failure handling and recovery

PRM must account for failures. A worker may crash, become unreachable,
lose its connection, or stop responding while holding an allocation.

The system must not assume that a missing worker has returned its
resources.

Recommended requirements:

### 9.1 Durable allocation records

The central owner must have a durable record of:

-   Allocation ID.
-   Resource pool ID.
-   Worker ID.
-   Allocated amount or quantity.
-   Amount currently available to the worker, where known.
-   Allocation status.
-   Creation and update versions.
-   Last confirmed activity or lease information.
-   Associated transaction or settlement references.

### 9.2 Idempotent operations

Allocation requests, payments, settlements, and recovery operations
should have unique operation IDs.

If a request is retried after a timeout, the runtime must be able to
determine whether it was already applied. A retry must not accidentally
apply the same payment or allocation twice.

### 9.3 Worker recovery

On restart, a worker should restore its state from durable records or
replayable transaction data. It should not simply recreate its original
allocation.

### 9.4 Leases and fencing

If allocations can expire or be reclaimed after a worker becomes
unresponsive, use lease/version controls or fencing tokens.

A stale worker must not be allowed to continue spending an allocation
after the central owner has reclaimed or reassigned it.

A timeout alone is not proof that a worker has stopped. Recovery must
prevent an old worker and a replacement worker from both using the same
allocation.

### 9.5 Reconciliation

The system should periodically compare durable central records, worker
records, and transaction history. Any discrepancy should be detected and
investigated, not silently corrected by overwriting values.

## 10. Financial correctness and transaction history

For a real financial application, PRM must sit on top of a proper
transaction model.

Important distinctions include:

-   **Available balance:** Funds currently permitted for new operations.
-   **Posted balance:** The balance represented by committed ledger
    entries.
-   **Reserved funds:** Funds committed to or held for an operation but
    not yet finally settled.
-   **Worker allocation:** Funds delegated to a worker's control.
-   **Pending transaction:** An operation that has been requested but is
    not yet committed.

An allocation should not be mistaken for income, expenditure, or a new
deposit. It is an internal movement of control over existing resources.

A financial implementation should use a durable, auditable ledger,
normally with balanced debit and credit entries. The ledger is the
authoritative history; worker-local balances are operational state that
can be rebuilt or reconciled from durable records.

A production banking system also needs suitable transaction isolation,
authorisation, audit, security, and regulatory controls. PRM by itself
does not provide these.

## 11. Other applications

The same mechanism can be generalised beyond money.

  Application            Central resource       Worker allocation
  ---------------------- ---------------------- -------------------------------------
  Banking                Account funds          Allocated spending balance
  Inventory              Warehouse stock        Allocated item quantities
  E-commerce             Available stock        Stock reserved for order processing
  Manufacturing          Raw materials          Production-line allocation
  Logistics              Vehicle capacity       Reserved load capacity
  Booking                Available seats        Allocated seat inventory
  Cloud infrastructure   Compute quota          Worker capacity allocation
  Gaming                 Shared resource pool   Local resource budget

The resource type and its rules determine what allocation, consumption,
return, and settlement mean.

PRM should therefore be generic rather than hard-coded for currency or
account balances.

## 12. Proposed Fusion architecture

A conceptual model could consist of four parts:

### 12.1 Resource Pool

The central owner of a resource. It tracks the total resource,
unallocated amount, active allocations, and resource movements.

### 12.2 Resource Allocation

A defined quantity or portion assigned to a worker. It has an identity,
owner, state, and lifecycle.

### 12.3 Resource Worker

An advanced service that processes operations against its own
allocation. It can request replenishment, return excess, and participate
in settlement.

### 12.4 Resource Coordinator

Coordinates allocation, replenishment, reclamation, large operations,
and recovery across the pool and its workers.

Conceptual example only:

``` fusion
resource AccountBalance {
    total: Decimal
    available: Decimal

    allocation {
        initial: 20000
        minimum: 2000
        maximum: 25000
        policy: Hybrid
    }
}

service AccountWorker {
    allocation: AccountBalance

    function deposit(amount: Decimal)
    function withdraw(amount: Decimal)
    function requestReplenishment()
    function settle()
}
```

This is illustrative syntax, not a final Fusion language specification.
The exact ownership, transaction, and resource semantics still need to
be designed.

## 13. Suggested runtime behaviour

PRM should be opt-in and available only to services that explicitly
declare a resource-pool or partitioned-resource policy.

Potential runtime responsibilities:

-   Maintain allocation ownership and versions.
-   Perform atomic allocation and reclamation.
-   Keep worker operations isolated from unrelated workers.
-   Provide safe local update semantics.
-   Coordinate replenishment and settlement.
-   Detect stale workers and prevent stale allocations from being
    reused.
-   Support durable operation IDs and idempotent retries.
-   Expose allocation and reconciliation metrics.
-   Provide configurable limits and failure policies.

The compiler should validate declarations and usage where possible. The
runtime must enforce correctness even when operations are concurrent or
workers fail.

## 14. When to use PRM

PRM is appropriate when:

-   A single logical resource is updated at very high frequency.
-   Many concurrent operations contend for the same central state.
-   Operations can be safely processed against independent portions of a
    resource.
-   Central coordination is more expensive than local processing.
-   The system can tolerate explicit allocation and settlement rules.

PRM is probably unnecessary when:

-   Transaction volume is low.
-   A normal service lock is sufficient.
-   Operations frequently require the entire resource.
-   Every operation depends on an immediate globally consistent view.
-   Allocation and reconciliation costs exceed the contention they are
    intended to remove.

Partitioning is not automatically faster. It trades frequent central
coordination for allocation management, local processing, and occasional
reconciliation. Performance should be measured against a simpler locked
or transactional implementation.

## 15. Design decisions still to be resolved

The following are open design questions, not settled requirements:

1.  Is an allocation a strict transfer of ownership, a reservation, or a
    delegated spending limit? These have different semantics and must
    not be mixed.
2.  Are worker allocations persistent across restarts, or restored from
    durable allocation and transaction records?
3.  Are workers long-lived services, temporary tasks, or dynamically
    managed runtime workers?
4.  Can one worker own allocations from multiple resource pools?
5.  Can one resource pool use different allocation policies for
    different workers?
6.  How are concurrent replenishment requests prioritised?
7.  Can workers transfer resources directly to each other, or must all
    transfers go through the coordinator?
8.  How are large operations coordinated across multiple workers?
9.  What consistency guarantees are required during worker failure and
    recovery?
10. Which resource types can use PRM, and what type-specific rules are
    required?

## 16. Recommended initial implementation scope

Keep the first implementation deliberately small.

### Phase 1: Single resource pool

-   One central resource owner.
-   Multiple independent workers.
-   Fixed initial allocations.
-   Atomic allocation and return.
-   Worker-local sequential processing.
-   Durable allocation records.
-   Basic reconciliation.

### Phase 2: Dynamic management

-   Replenishment thresholds.
-   Maximum and minimum allocation settings.
-   Excess resource return.
-   Allocation request queue.
-   Configurable failure behaviour.

### Phase 3: Reliability

-   Idempotent operations.
-   Worker restart and recovery.
-   Lease/version or fencing support.
-   Durable transaction history.
-   Reconciliation and discrepancy reporting.

### Phase 4: Advanced coordination

-   Large operations across multiple workers.
-   Resource transfers between workers.
-   Prioritised allocation.
-   Different worker policies.
-   Additional resource types.

------------------------------------------------------------------------

## 17. Key design principle

**Partition the resource so independent workers can operate locally, and
coordinate centrally only when resources must be allocated, reclaimed,
or reconciled.**

PRM is an advanced Fusion service capability intended to reduce
contention around heavily shared resources. It should complement normal
concurrency mechanisms such as atomic operations, locks, and
transactions---not replace them.

The objective is not to eliminate coordination. It is to reduce
unnecessary coordination while preserving resource correctness,
traceability, and recoverability.
