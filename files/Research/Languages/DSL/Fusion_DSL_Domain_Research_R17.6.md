# Fusion DSL Domain Research
**Research basis:** Claude Code prompt, Fusion R17.6  
**Prepared:** 13 December 2026  
**Purpose:** Research input for `files/Research/Languages/DSL/`. This document is evidence and design input, not a set of Fusion language decisions.

## Reading this research correctly

- The six Fusion levels are treated as described in the prompt: **1 Words, 2 Sugar, 3 Builder blocks, 4 Checked text, 5 Own grammar, 6 DSL package**.
- Examples are illustrative proposed Fusion syntax, not claims about syntax already implemented by Fusion.
- **Compile-time** means a property can be established from the source and declared types/constants. **Runtime** means the check depends on values only known while the program runs. **External** means the check depends on law, a database, an instrument, a market, a clinician, or another authority.
- A compiler can prove that a journal's debits equal its credits; it cannot prove that the entries describe a real transaction. It can check dimensional compatibility; it cannot prove that a sensor is calibrated.
- Precision is domain- and instrument-dependent. The ranges below are typical data representations, not universal legal or scientific requirements.
- Financial and clinical examples are descriptive software-model examples, not financial, diagnostic, or treatment instructions.

# Cross-domain design findings

- **Build a shared measurement foundation before individual DSLs.** Quantities need dimensions, units, conversion rules, uncertainty, and explicit handling of affine units (for example °C versus temperature differences).
- **Separate a quantity's dimension from its unit and its meaning.** `10 m` and `10 s` are dimensionally different; `10 m` of cable and `10 m` of elevation share a dimension but not necessarily a domain meaning.
- **Do not make all decimal-looking values `double`.** Money, counts, identifiers, probabilities, measured quantities, and rates have different semantics. Money usually needs decimal or integer-minor-unit arithmetic; measurements need uncertainty and significant-figure policy.
- **Make time explicit.** Distinguish an instant, local date, local time, duration, calendar period, and recurring schedule. A date without a timezone is not an instant.
- **Represent provenance.** Domain values often need source, method, timestamp, calibration, version, jurisdiction, or reference dataset.
- **Prefer constraints attached to named types.** `Coupon`, `DnaSequence`, `AccountNumber`, `Pressure`, and `MedicationOrder` should carry domain invariants instead of scattering checks through application code.
- **Treat external standards as importable vocabularies and exchange schemas, not as proof of truth.** Standards improve consistent representation and exchange; they do not validate every business or scientific assertion.
- **Do not overuse Level 5.** A dedicated grammar is justified when domain users already work in a stable notation (for example reaction equations, control logic, or rule tables). Most domains can begin with Levels 1–3 and Level 6 packaging.
- **Version the DSL package and its rule sets.** Tax rules, accounting standards, clinical terminology, engineering codes, and reference datasets change. A build should identify which version was used.
- **No hidden data fetching.** Keep the prompt's rule: callers pass rates, prices, reference tables, constants, and other changing inputs explicitly, or use a separately visible integration layer.

## 1. Financial

### 1.1 Banking and payments

**Customer vocabulary**
- Nouns: account, account holder, balance, available balance, transaction, payment, transfer, beneficiary, payer, payee, mandate, statement, fee, overdraft, settlement, reference.
- Verbs: deposit, withdraw, transfer, debit, credit, authorize, reject, clear, settle, reconcile, reverse, refund, charge.

**Units and value types**
- `Money<Currency>`; ISO 4217 currency code; integer minor units or fixed-scale decimal.
- Amount, fee, interest rate, exchange rate, percentage, account identifier, routing identifier, payment reference.
- `Instant`, `LocalDate`, `ZonedDateTime`, `Duration`; preserve transaction and settlement timestamps separately.
- Precision: currency minor-unit rules vary (often 2 decimals, but not universally); rates may need more precision than displayed amounts.

**Rules**
- Compile-time: currency mismatch on addition; required fields for a payment type; identifier format when statically known; no implicit conversion between account IDs and ordinary strings.
- Runtime: sufficient available funds, limits, duplicate/idempotency checks, valid account status, authorization, cutoff times.
- External: sanctions/AML screening, account ownership, bank-network acceptance, current balance from ledger/core banking.
- Reconcile ledger postings and payment lifecycle states; do not treat `authorized`, `cleared`, and `settled` as synonyms.

**Three Fusion examples**
```fusion
// Level 1: domain words and typed money
Money<ZAR> transferAmount = 250.00<ZAR>
Payment payment = Transfer(from: salaryAccount, to: rentAccount, amount: transferAmount)

// Level 2: readable payment shorthand
sugar transfer {amount} from {source} to {destination} : Transfer(source, destination, amount)

// Level 3: group a payment instruction around its payment object
Payment batch = payments {
    transfer 250.00<ZAR> from salaryAccount to rentAccount
    charge fee 2.50<ZAR>
}
```

**Existing standards / what Fusion can learn**
- **ISO 20022**: financial message models for payments and other financial services. Learn its structured business concepts, message lifecycle, code sets, and explicit versioning; do not copy its XML message syntax as Fusion source syntax. The 2026 ISO 20022-1 edition describes the metamodel behind message models.
- **ISO 4217**: currency codes and minor-unit relationships. Use it as a source for currency identity and metadata, while keeping currency rules versioned.
- **BIC / IBAN conventions**: identifiers and validation formats used in relevant payment networks and jurisdictions; validation does not prove account existence.
- **SEPA payment schemes**: useful examples of scheme-specific payment rules layered over general payment concepts.

**Pitfalls**
- Mixing currencies or treating an exchange rate as timeless.
- Confusing available, ledger, and cleared balances.
- Duplicate payment retries; idempotency keys matter.
- Reversals are not always equivalent to deleting the original transaction.
- Time zones, bank holidays, cut-off times, and value dates.
- Rounding each line versus rounding only at settlement can produce different totals.

### 1.2 Accounting and double-entry bookkeeping

**Customer vocabulary**
- Nouns: account, chart of accounts, journal, journal entry, debit, credit, ledger, general ledger, subledger, asset, liability, equity, revenue, expense, accrual, depreciation.
- Verbs: post, journalize, accrue, defer, recognize, reconcile, close, reverse, allocate, depreciate, amortize, consolidate, report.

**Units and value types**
- `Money<Currency>`, account code, debit/credit side, accounting period, fiscal year, date, exchange rate, quantity, tax category.
- Decimal/fixed-point values for postings; separate transaction currency, functional currency, and presentation currency.
- Precision: postings usually respect currency precision, while allocation and FX calculations may require extra internal precision and documented rounding.

**Rules**
- Compile-time: a journal builder can require balanced debit/credit totals for each currency or require an explicit FX balancing entry; account codes can be typed.
- Runtime: period open/closed, account permitted for posting, authorization, duplicate journal, valid source document.
- External: applicable accounting framework, tax law, auditor policy, and evidence that a transaction occurred.
- Keep immutable posted journals; corrections should be reversals/adjustments with traceability.

**Three Fusion examples**
```fusion
// Level 1: journal and account types
JournalEntry rent = Entry(date: 2026-12-01) {
    debit RentExpense 12000.00<ZAR>
    credit Bank 12000.00<ZAR>
}

// Level 3: a journal builder can check balance at block close
Journal monthEnd = journal {
    debit DepreciationExpense 500.00<ZAR>
    credit AccumulatedDepreciation 500.00<ZAR>
}

// Level 6: import the accounting vocabulary and framework-specific rules
import dsl com.fusion.accounting.ifrs
```

**Existing standards / what Fusion can learn**
- **IFRS Accounting Standards**: recognition, measurement, presentation, and disclosure rules. They are accounting rules, not a programming language. Model framework-specific policies as versioned rule packages.
- **XBRL**: digital business reporting with taxonomies, facts, contexts, units, and validation. Learn reusable concept definitions, taxonomy extension, and machine-checkable reporting constraints.
- **ISO 20022**: useful for bank statement and payment-message integration, not for defining the accounting ledger itself.
- **SAICA / local GAAP and tax guidance**: jurisdiction-specific accounting practice must remain distinct from generic double-entry mechanics.

**Pitfalls**
- Debits and credits are not inherently positive and negative values; their meaning depends on account type and convention.
- A balanced journal can still be wrong.
- Mixing cash basis and accrual basis.
- Incorrect cut-off, period, tax treatment, or foreign-currency revaluation.
- Premature rounding; untraceable manual adjustments; changing posted entries in place.

### 1.3 Insurance

**Customer vocabulary**
- Nouns: policy, policyholder, insured, beneficiary, premium, coverage, exclusion, endorsement, claim, claimant, loss, deductible, excess, limit, reserve, risk.
- Verbs: underwrite, quote, bind, insure, renew, endorse, cancel, lapse, claim, assess, reserve, settle, decline, reinsure.

**Units and value types**
- Money, premium frequency, percentage, probability, exposure, duration, date ranges, risk class, coverage limit, deductible/excess.
- Rates and actuarial assumptions need explicit basis, effective date, population, and version.
- Precision depends on currency, policy wording, actuarial model, and jurisdiction.

**Rules**
- Compile-time: policy components require typed coverage, limits, dates, and insured objects; incompatible coverage units should fail.
- Runtime: eligibility, policy in-force status, waiting periods, claims limits, duplicate claims, underwriting thresholds.
- External: legal policy wording, fraud assessment, medical/engineering evidence, regulatory capital rules.
- A claim's eligibility is not the same as its payable amount.

**Three Fusion examples**
```fusion
// Level 1: insurance domain types
Coverage building = PropertyCoverage(limit: 2000000.00<ZAR>, excess: 5000.00<ZAR>)

// Level 2: policy shorthand
sugar cover {asset} up to {limit} excess {excess} : PropertyCoverage(asset, limit, excess)

// Level 3: assemble a policy
Policy homePolicy = policy {
    insure house
    cover building up to 2000000.00<ZAR> excess 5000.00<ZAR>
    premium monthly 850.00<ZAR>
}
```

**Existing standards / what Fusion can learn**
- **Solvency II**: risk-based prudential regime with quantitative, governance/risk-management, and reporting pillars. Learn separation of valuation/capital calculations, governance controls, and reporting.
- **IFRS 17**: accounting for insurance contracts; useful for contract grouping, fulfilment cash flows, and service-margin concepts.
- **ACORD data standards**: insurance data exchange models. Learn interoperable policy, party, and claims structures.

**Pitfalls**
- Confusing premium, insured value, coverage limit, reserve, and claim payment.
- Policy wording and endorsements alter coverage.
- Claims may span multiple coverage sections and periods.
- Correlated risks, model assumptions, inflation, and reinsurance dependencies.
- Jurisdiction and effective date are essential.

### 1.4 Trading and financial markets

**Customer vocabulary**
- Nouns: instrument, security, symbol, ticker, order, bid, ask, spread, quote, trade, fill, position, portfolio, liquidity, margin, settlement.
- Verbs: buy, sell, bid, ask, submit, cancel, amend, execute, fill, match, hedge, short, mark, settle, allocate.

**Units and value types**
- Price, quantity, currency, tick size, lot size, percentage, yield, basis points, volatility, timestamp, market session.
- Decimal price and integer quantity where instrument rules require; exact tick/lot metadata is instrument-specific.
- Use event time, receive time, and execution time distinctly.

**Rules**
- Compile-time: order side/type, instrument-specific quantity/price types, currency compatibility, explicit time-in-force.
- Runtime: price bands, market state, buying power, position limits, margin, order validity, partial fills.
- External: live quotes, exchange rules, trading halts, regulatory restrictions, broker acceptance.
- Never imply that compile-time validation guarantees execution or a market price.

**Three Fusion examples**
```fusion
// Level 1: typed order
Order order = LimitOrder(symbol: "ABC", side: Buy, quantity: 100<shares>, limit: 42.50<USD>)

// Level 2: market vocabulary sugar
sugar buy {quantity} {symbol} at limit {price} : LimitOrder(symbol, Buy, quantity, price)

// Level 3: readable order batch
Orders opening = orders {
    buy 100 shares ABC at limit 42.50<USD>
    sell 20 shares XYZ at market
}
```

**Existing standards / what Fusion can learn**
- **FIX Protocol**: widely used electronic trading messaging for pre-trade, order, execution, and market data workflows. Learn explicit order-state transitions, message semantics, and extensible enumerations.
- **FpML**: structured representation and exchange of derivatives transactions and lifecycle processes. Learn product decomposition and event/process modelling.
- **ISO 10962 (CFI)**: classification of financial instruments; useful typed classification, not pricing semantics.

**Pitfalls**
- Confusing quote, order, trade, and settlement.
- Partial fills and asynchronous order-state changes.
- Stale market data, timestamp ordering, and market calendars.
- Tick size, lot size, corporate actions, splits, and currency.
- Floating-point price calculations and unmodelled fees.

### 1.5 Payroll and employee compensation

**Customer vocabulary**
- Nouns: employee, employer, payslip, salary, wage, hours, overtime, allowance, deduction, benefit, tax, contribution, leave, pay period, gross pay, net pay.
- Verbs: hire, pay, accrue, deduct, withhold, contribute, calculate, approve, reconcile, terminate, report.

**Units and value types**
- Money, hours, days, pay period, percentage, tax code, employee identifier, date, leave balance.
- Decimal hours or minutes; fixed-point currency; rates need effective dates.
- Precision: payroll currency rounding and statutory rules are jurisdiction-specific.

**Rules**
- Compile-time: distinguish gross, taxable, and net pay; type hours and money; require a pay period and currency.
- Runtime: overtime eligibility, leave balance, payroll cutoff, employee status, statutory thresholds and deductions.
- External: current tax tables, employment law, collective agreements, pension/benefit rules.
- Payroll calculations need auditable inputs and a reproducible rule version.

**Three Fusion examples**
```fusion
// Level 1: named payroll values
PayPeriod period = Monthly(2026, 12)
Money<ZAR> gross = salary + overtimePay + allowance

// Level 2: readable payroll formula
sugar net pay from {gross} less {deductions} : NetPay(gross, deductions)

// Level 3: payslip builder
Payslip slip = payslip(employee) {
    add salary 28000.00<ZAR>
    add overtime 6.5<hour>
    deduct pension 5.0<percent>
    calculate tax using taxTable
}
```

**Existing standards / what Fusion can learn**
- **ISO 20022 payroll messages**: structured salary/payment instructions; learn separation of payroll calculation from payment transmission.
- **XBRL**: reporting concepts and validation.
- **Local statutory payroll specifications**: tax and social-contribution rules should be versioned by jurisdiction and tax year.

**Pitfalls**
- Gross pay, taxable income, take-home pay, and employer cost are different.
- Overtime, leave, bonuses, benefits, and deductions vary by law/contract.
- Tax tables change; historical payslips must retain the rule version used.
- Rounding per employee versus aggregate remittance.
- Incorrect effective dates and employee classification.

### 1.6 Tax and statutory reporting

**Customer vocabulary**
- Nouns: taxpayer, tax year, tax period, taxable income, deduction, allowance, exemption, credit, liability, return, assessment, withholding, VAT, input tax, output tax, capital gain.
- Verbs: declare, assess, deduct, exempt, withhold, remit, claim, file, amend, audit, carry forward, reconcile.

**Units and value types**
- Money, percentage, date, tax period, jurisdiction, tax category, tax identifier, residency status, transaction classification.
- Use fixed-point money and effective-dated rates/brackets; preserve source and jurisdiction.
- Precision and rounding are prescribed by the relevant tax authority and tax type.

**Rules**
- Compile-time: tax category types; required supporting data fields; incompatible jurisdiction types.
- Runtime: threshold/bracket calculations, eligibility, period aggregation, filing deadlines, validation against transaction records.
- External: current statutes, rulings, taxpayer-specific facts, authority acceptance.
- Never hard-code a single tax rate as a universal language rule.

**Three Fusion examples**
```fusion
// Level 1: typed tax concepts
TaxPeriod period = TaxYear(2026)
TaxableIncome income = CalculateTaxableIncome(pay, allowedDeductions)

// Level 2: tax vocabulary sugar
sugar claim {amount} as {category} : TaxClaim(amount, category)

// Level 3: return assembly
TaxReturn return = taxReturn(jurisdiction: SouthAfrica, period: period) {
    declare employmentIncome 420000.00<ZAR>
    claim deduction retirementContribution
    calculate using suppliedTaxRules
}
```

**Existing standards / what Fusion can learn**
- **OECD tax standards and model conventions**: common concepts for cross-border tax and information exchange; learn jurisdiction-aware modelling.
- **XBRL taxonomies**: digital filing/reporting facts and validation.
- **IFRS IAS 12**: accounting treatment of current and deferred income taxes; importantly, accounting profit and taxable profit differ.
- **SA Revenue Service (SARS) specifications**: local return structures and tax-year rules for South African implementations.

**Pitfalls**
- Tax law changes by jurisdiction and effective date.
- Taxable income is not necessarily accounting profit or cash received.
- Withholding, VAT, income tax, and capital gains tax are distinct.
- Rounding, carry-forwards, exemptions, residency, and source rules.
- Do not silently fetch tax rates; pass a dated rule set explicitly.

### 1.7 Lending and loans

**Customer vocabulary**
- Nouns: borrower, lender, principal, interest, rate, term, instalment, repayment, arrears, balance, collateral, security, amortization, default, credit score, affordability.
- Verbs: lend, borrow, accrue, capitalize, amortize, repay, refinance, defer, restructure, default, secure, release.

**Units and value types**
- Money, annual/monthly rate, basis points, duration, payment frequency, date, probability/risk score, collateral valuation.
- Decimal rates with stated compounding convention; money fixed-point; dates and calendars explicit.
- Precision depends on contract and local law.

**Rules**
- Compile-time: rate basis and payment frequency explicit; principal and repayment currencies match; distinguish nominal/effective rates.
- Runtime: affordability, payment schedule, balance evolution, fees, early settlement, arrears.
- External: credit bureau data, collateral valuation, applicable consumer-credit law, lender approval.
- Amortization calculations require defined day-count, compounding, and rounding conventions.

**Three Fusion examples**
```fusion
// Level 1: loan types
Loan homeLoan = Loan(principal: 1500000.00<ZAR>, annualRate: 10.5<percent>, term: 240<month>)

// Level 2: loan vocabulary
sugar repay {amount} toward {loan} : MakeRepayment(loan, amount)

// Level 3: repayment schedule
Schedule plan = repaymentSchedule(homeLoan) {
    frequency monthly
    interest dayCount Actual365
    calculate installments
}
```

**Existing standards / what Fusion can learn**
- **FpML loan products**: structured loan and lifecycle representations; learn explicit contract terms and events.
- **ISO 20022**: payment and account-servicing messages.
- **IFRS 9**: financial instrument classification, impairment, and expected credit loss concepts; accounting rules are not a consumer loan calculator.

**Pitfalls**
- Nominal versus effective interest; fixed versus variable rates.
- Day-count convention, payment timing, compounding, and fees.
- Extra repayments and rate resets change schedules.
- Credit score is not a deterministic guarantee of repayment.
- Contractual and legal disclosures may differ from model assumptions.

## 2. Engineering

### 2.1 Civil and structural engineering

**Customer vocabulary**
- Nouns: site, foundation, footing, column, beam, slab, wall, load, span, deflection, stress, strain, reinforcement, concrete, soil, factor of safety.
- Verbs: survey, excavate, pour, reinforce, brace, anchor, load, support, span, inspect, certify, calculate.

**Units and value types**
- Length, area, volume, mass, force, pressure/stress, moment, density, acceleration, temperature, time.
- Common SI units: m, mm, m², m³, kg, N, kN, Pa, MPa, kN·m.
- Precision follows survey equipment, drawings, construction tolerances, and design codes.

**Rules**
- Compile-time: dimensional analysis; compatible load/strength units; geometry constraints; typed material grades.
- Runtime: structural calculations, load combinations, soil parameters, deflection and stability checks.
- External: building codes, site investigation, material certificates, licensed engineer review.
- Safety factors and load combinations are code- and design-situation-specific.

**Three Fusion examples**
```fusion
// Level 1: physical quantities
Length span = 6.0<m>
Pressure soilBearing = 180<kPa>

// Level 2: engineering shorthand
sugar beam {width} by {depth} over {span} : Beam(width, depth, span)

// Level 3: structural model
Structure frame = structure {
    column height 3.2<m> material ConcreteC30
    beam span 6.0<m> material SteelS355
    apply deadLoad 12<kN>
    check deflection and strength
}
```

**Existing standards / what Fusion can learn**
- **Eurocodes (EN 1990–1999)**: structural design basis and material-specific design rules. Learn explicit design situations, load combinations, material properties, and National Annex variation.
- **ASCE 7**: minimum design loads and associated criteria in relevant US practice.
- **ASME Y14.5 GD&T**: formal geometric tolerancing; useful for representing tolerances as constraints rather than plain text.
- **ISO 80000 / SI**: quantity and unit foundations.

**Pitfalls**
- Mixing force, mass, pressure, and stress.
- Confusing characteristic, nominal, design, and measured values.
- Incorrect load combinations, boundary conditions, or material assumptions.
- Unit conversions and rounding before final checks.
- A mathematically passing model is not a substitute for code compliance or professional review.

### 2.2 Electrical and electronics engineering

**Customer vocabulary**
- Nouns: voltage, current, resistance, power, energy, charge, circuit, node, branch, ground, capacitor, resistor, inductor, diode, transistor, frequency.
- Verbs: connect, supply, conduct, switch, rectify, amplify, regulate, measure, ground, charge, discharge, simulate.

**Units and value types**
- V, A, Ω, W, Wh, J, C, F, H, Hz, s, °C; complex impedance and phasors.
- Tolerances, nominal values, RMS/peak values, frequency, phase, and waveform types.
- Precision follows component tolerance, instrument accuracy, and simulation model.

**Rules**
- Compile-time: dimensional correctness; AC/DC and RMS/peak distinctions; typed signal interfaces; polarity and pin constraints where statically declared.
- Runtime: voltage/current limits, thermal limits, timing, circuit simulation and fault detection.
- External: component datasheets, safety standards, actual circuit measurements.
- Circuit connectivity and electrical semantics are candidates for a specialised notation only if the package models them rigorously.

**Three Fusion examples**
```fusion
// Level 1: typed electrical values
Voltage supply = 12.0<V>
Resistance load = 220<ohm>
Current current = supply / load

// Level 2: circuit vocabulary
sugar resistor {name} value {resistance} : Resistor(name, resistance)

// Level 3: circuit builder
Circuit indicator = circuit {
    source supply 12<V>
    connect supply through resistor("R1", 220<ohm>)
    connect to led("D1")
    measure current and voltage
}
```

**Existing standards / what Fusion can learn**
- **SPICE / ngspice**: circuit description and numerical simulation. Learn component models, nodes, analyses, and explicit simulation directives.
- **VHDL / IEEE 1076**: hardware description with strong typing and concurrency; learn precise signal and timing semantics.
- **SystemVerilog / IEEE 1800**: RTL, behavioral/gate-level modelling, assertions, and verification; learn testbench and assertion integration.
- **IEC 60617**: graphical symbols for diagrams; useful for import/export, not necessarily textual syntax.

**Pitfalls**
- RMS versus peak; voltage versus voltage drop; current direction conventions.
- Ideal components versus real parasitics.
- Floating-point solver tolerances and convergence.
- Ground/reference node ambiguity; floating inputs.
- Component ratings and thermal conditions are external facts.

### 2.3 Mechanical engineering

**Customer vocabulary**
- Nouns: shaft, bearing, gear, torque, force, speed, acceleration, mass, inertia, friction, pressure, flow, stress, strain, tolerance, vibration.
- Verbs: rotate, transmit, support, lubricate, mesh, compress, expand, deform, balance, machine, assemble, inspect.

**Units and value types**
- m, mm, kg, N, N·m, rad/s, rpm, Pa, W, J, kg·m², m/s², Hz.
- Material properties, surface finish, fits, tolerances, safety factors, and operating ranges.
- Precision follows manufacturing capability, measurement equipment, and design standard.

**Rules**
- Compile-time: dimensional checks; compatible shaft/bearing interfaces; typed torque, speed, and geometry; tolerance ranges.
- Runtime: fatigue, thermal, vibration, wear, dynamic loads, and simulation.
- External: material certificates, lubrication specification, manufacturing capability, applicable standards.
- Tolerances should model nominal value plus permitted variation, not just a rounded scalar.

**Three Fusion examples**
```fusion
// Level 1: mechanical quantities
Torque driveTorque = 45<N*m>
AngularSpeed speed = 1500<rpm>

// Level 2: component shorthand
sugar shaft {name} diameter {diameter} length {length} : Shaft(name, diameter, length)

// Level 3: drivetrain builder
DriveTrain motor = drivetrain {
    motor torque 45<N*m> speed 1500<rpm>
    gear ratio 3.0
    connect output to bearing("B1")
    check speed and torque limits
}
```

**Existing standards / what Fusion can learn**
- **ASME Y14.5**: geometric dimensioning and tolerancing. Learn datum references, geometric controls, and tolerance interpretation.
- **ISO GPS standards**: geometrical product specifications and verification; learn the distinction between design specification and measurement.
- **Modelica**: equation-based multi-domain physical models; learn reusable components and acausal connections.

**Pitfalls**
- rpm versus rad/s; torque versus energy.
- Nominal dimensions versus tolerance limits.
- Static strength versus fatigue life.
- Friction, heat, lubrication, and wear assumptions.
- Manufacturing process capability and measurement uncertainty.

### 2.4 Control systems and embedded engineering

**Customer vocabulary**
- Nouns: sensor, actuator, controller, setpoint, feedback, error, plant, state, signal, sample, cycle, interrupt, timer, register, watchdog, safety interlock.
- Verbs: sense, sample, filter, compare, control, actuate, trigger, latch, reset, calibrate, debounce, monitor.

**Units and value types**
- Physical quantities plus sample counts, clock cycles, milliseconds, hertz, bit widths, signedness, voltage levels, and state enums.
- Fixed-point and integer representations are often important in constrained targets.
- Timing precision and jitter budgets depend on the hardware and control loop.

**Rules**
- Compile-time: signal dimension/type compatibility; bit width; register range; state-machine exhaustiveness; task and timing declarations.
- Runtime: deadline misses, sensor range, watchdog, interlocks, fault states, saturation, and safe-state behavior.
- External: hardware datasheets, safety certification, plant behaviour, real-time scheduling guarantees.
- Concurrency and timing semantics must be explicit; ordinary sequential syntax can hide dangerous assumptions.

**Three Fusion examples**
```fusion
// Level 1: signal types
Signal<Temperature<C>> roomSensor
Duration samplePeriod = 10<ms>

// Level 2: control vocabulary
sugar when {signal} exceeds {limit} : Above(signal, limit)

// Level 3: control block
Controller thermostat = controller {
    read roomSensor every 10<ms>
    compare with setpoint 21<C>
    actuate heater when below setpoint
    on sensorFault enter SafeState
}
```

**Existing standards / what Fusion can learn**
- **IEC 61131-3:2025**: PLC programming languages including Structured Text, Ladder Diagram, Function Block Diagram, and Sequential Function Chart. Learn function blocks, explicit controller execution models, and industrial vocabulary.
- **IEC 61508**: functional safety lifecycle and safety integrity concepts; learn traceable safety requirements and verification boundaries.
- **Modelica**: continuous-time and discrete-time system models.
- **SystemVerilog Assertions**: formalized temporal properties for hardware verification.

**Pitfalls**
- Race conditions, timing jitter, missed deadlines, and blocking operations.
- Integer overflow, fixed-point scaling, and ADC quantization.
- Sensor calibration, noise, drift, and stale samples.
- Fail-safe versus fail-operational design.
- A type-safe program is not automatically functionally safe.

### 2.5 Manufacturing and production

**Customer vocabulary**
- Nouns: product, part, component, bill of materials, work order, routing, operation, batch, lot, workstation, machine, yield, scrap, rework, cycle time, quality.
- Verbs: manufacture, assemble, machine, inspect, test, schedule, dispatch, consume, produce, reject, rework, trace.

**Units and value types**
- Count, mass, length, volume, time, rate, yield percentage, defect count, lot/batch IDs, revision, machine state.
- Serial numbers and part numbers are identifiers, not quantities.
- Precision varies by process, machine, and quality plan.

**Rules**
- Compile-time: BOM component types and units; valid routing steps; required operation inputs; revision compatibility.
- Runtime: stock availability, machine capacity, process limits, quality gates, traceability, batch completion.
- External: approved process plans, supplier certificates, inspection standards, operator authorization.
- Production sequence and recipe should be auditable and versioned.

**Three Fusion examples**
```fusion
// Level 1: manufacturing concepts
Part housing = PartNumber("HSG-100", revision: "C")
Quantity required = 4<item>

// Level 2: production shorthand
sugar make {quantity} of {part} : WorkOrder(part, quantity)

// Level 3: route builder
WorkOrder order = workOrder(housing, quantity: 4) {
    operation cut on LaserCutter
    operation bend on PressBrake
    inspect dimensions using HousingPlanC
    record batch and operator
}
```

**Existing standards / what Fusion can learn**
- **ISA-95 / IEC 62264**: enterprise-control system integration and manufacturing operations models. Learn the boundary between business planning and plant operations.
- **ISA-88 / IEC 61512**: batch control models, equipment hierarchy, recipes, and procedures. Learn reusable recipe/process definitions.
- **STEP / ISO 10303**: product model data exchange; learn structured product definition and lifecycle exchange.
- **OPC UA**: industrial interoperability and information modelling.

**Pitfalls**
- Confusing part number, revision, serial number, and batch.
- Unit-of-measure conversion in BOMs.
- Rework and scrap not represented in material accounting.
- Machine state, downtime, and quality holds.
- Traceability gaps between supplier lot, production batch, and finished product.

### 2.6 Chemical and process engineering

**Customer vocabulary**
- Nouns: feed, product, reactant, reagent, catalyst, reactor, vessel, batch, concentration, flow rate, pressure, temperature, yield, conversion, selectivity, residence time.
- Verbs: react, mix, separate, distil, heat, cool, pressurize, neutralize, dilute, filter, pump, vent, sample.

**Units and value types**
- mol, kg, g, L, m³, mol/L, kg/s, mol/s, Pa, bar, K, °C, J, kJ, W, kW, s.
- Concentration basis must be explicit (mass/volume, molar, mass fraction, etc.).
- Precision follows analytical method, sensor, and process control needs.

**Rules**
- Compile-time: dimensional analysis; concentration basis; stoichiometric element balance for declared reactions; compatible flow units.
- Runtime: mass/energy balance, equilibrium, kinetics, process constraints, heat transfer, and safety limits.
- External: material properties, validated reaction data, plant conditions, process-safety review.
- Reaction balancing is only valid for a declared reaction model; real processes may have side reactions and time-dependent pathways.

**Three Fusion examples**
```fusion
// Level 1: chemical quantities
Amount ethanol = 2.0<mol>
Temperature reactorTemp = 350<K>

// Level 4: checked reaction text, parsed and validated by a Reaction type
Reaction synthesis = "2 H2 + O2 -> 2 H2O"

// Level 3: process recipe
ProcessBatch batch = process {
    charge ethanol 2.0<mol>
    set reactorTemp to 350<K>
    hold for 30<min>
    record yield and material balance
}
```

**Existing standards / what Fusion can learn**
- **IUPAC nomenclature and Gold Book**: chemical names, symbols, and definitions. Learn authoritative vocabularies and clear distinctions between terms.
- **SMILES**: compact line notation for molecular structures. Learn checked-text parsing, canonicalization, and structure validation.
- **InChI**: standardized chemical structure identifier; useful for stable identity separate from display name.
- **Modelica**: process and physical system simulation; useful for component equations.
- **ISA-88**: batch recipe and equipment model.

**Pitfalls**
- Molarity versus molality, mass fraction, and volume fraction.
- Gauge versus absolute pressure; Celsius versus Kelvin.
- Stoichiometric idealization versus actual reaction network.
- Non-ideal mixtures, temperature dependence, side products, and kinetics.
- Significant figures, sensor calibration, and unit conversion.

## 3. Science

### 3.1 Physics

**Customer vocabulary**
- Nouns: particle, field, force, mass, energy, momentum, velocity, acceleration, displacement, wavelength, frequency, charge, potential, pressure, temperature, uncertainty.
- Verbs: measure, observe, accelerate, interact, conserve, propagate, emit, absorb, scatter, integrate, differentiate, fit.

**Units and value types**
- SI base and derived units: m, kg, s, A, K, mol, cd, N, J, W, Pa, C, V, T, Hz.
- Vectors, tensors, complex values, dimensioned scalars, uncertainty, probability distributions, constants.
- Precision must include uncertainty, resolution, significant figures, and provenance.

**Rules**
- Compile-time: dimensional analysis; vector/tensor shape; unit-aware equations; declared constant dimensions.
- Runtime: numerical stability, conservation checks, boundary conditions, fit quality, uncertainty propagation.
- External: experimental calibration, accepted constants, instrument metadata, peer-reviewed model assumptions.
- Physical laws are model assumptions; type checking can catch dimensional errors, not establish that a model describes nature.

**Three Fusion examples**
```fusion
// Level 1: dimensioned values
Mass bodyMass = 2.0<kg>
Velocity speed = 5.0<m/s>
Momentum p = bodyMass * speed

// Level 2: physics vocabulary
sugar kinetic energy of {mass} moving at {speed} : 0.5 * mass * speed^2

// Level 3: experiment model
Experiment dropTest = experiment {
    object mass 2.0<kg>
    measure position every 1<ms>
    calculate velocity and acceleration
    report uncertainty
}
```

**Existing standards / what Fusion can learn**
- **SI Brochure / BIPM**: SI definitions and units. Learn coherent unit systems and unambiguous symbols.
- **ISO 80000**: quantities and units across science and technology.
- **NIST CODATA**: recommended fundamental constants with source/version context.
- **HDF5 / NetCDF**: scientific data storage; learn metadata, dimensions, and scalable arrays.

**Pitfalls**
- Dimensional mismatch hidden by bare numbers.
- Uncertainty omitted or incorrectly propagated.
- Coordinate-system and sign conventions.
- Floating-point cancellation, overflow, and solver error.
- Treating constants and measured values as having the same provenance.

### 3.2 Chemistry

**Customer vocabulary**
- Nouns: atom, molecule, element, compound, ion, bond, reactant, product, solvent, solute, concentration, solution, catalyst, pH, molar mass, equilibrium.
- Verbs: dissolve, react, oxidize, reduce, precipitate, titrate, dilute, neutralize, synthesize, separate, analyze.

**Units and value types**
- mol, mmol, g, kg, L, mL, mol/L, g/L, K, °C, Pa, pH, absorbance, wavelength.
- Chemical identity, formula, charge, isotope, stereochemistry, concentration basis, purity.
- Precision follows analytical method and uncertainty; pH is logarithmic and should not be treated as an ordinary linear quantity.

**Rules**
- Compile-time: parse formulas; check charge and element balance for declared reactions; dimension-check concentrations and quantities.
- Runtime: equilibrium, kinetics, solubility, measured pH, temperature-dependent properties.
- External: reagent identity/purity, lab measurement, safety data, validated thermodynamic data.
- A balanced equation does not establish reaction feasibility or yield.

**Three Fusion examples**
```fusion
// Level 1: chemical identities and amounts
Compound water = H2O
Amount hydrogen = 2.0<mol>

// Level 4: checked formula text
Compound salt = "NaCl"

// Level 3: reaction builder
Reaction neutralization = reaction {
    react acid
    react base
    produce salt and water
    verify element and charge balance
}
```

**Existing standards / what Fusion can learn**
- **IUPAC Gold Book and Color Books**: terminology, nomenclature, symbols, and quantities. Learn stable, cited domain definitions.
- **SMILES / OpenSMILES**: textual molecular representation; learn checked text and structure identity.
- **InChI**: standardized molecular identifier.
- **Chemistry Development Kit (CDK)**: software toolkit for chemical structures and cheminformatics; useful implementation reference, not a language standard.

**Pitfalls**
- Formula text versus actual molecular structure.
- Oxidation state, charge, isotope, and stereochemistry omitted.
- Molarity depends on solution volume and temperature.
- pH logarithmic scale; activity differs from concentration.
- Reaction balancing versus reaction mechanism, kinetics, and yield.

### 3.3 Statistics and data analysis

**Customer vocabulary**
- Nouns: dataset, sample, population, variable, observation, distribution, mean, median, variance, standard deviation, confidence interval, hypothesis, correlation, regression, outlier, residual.
- Verbs: sample, summarize, normalize, estimate, test, compare, correlate, regress, classify, predict, validate, visualize.

**Units and value types**
- Counts, ratios, percentages, probabilities, rates, dates, categories, vectors, matrices, distributions, confidence levels.
- Statistical values need method, sample definition, missing-data policy, and population context.
- Precision depends on sample size, measurement resolution, and model assumptions.

**Rules**
- Compile-time: distinguish categorical, ordinal, and numeric variables; type-check dimensions; validate model input shapes.
- Runtime: sample-size checks, missingness, model convergence, assumptions, confidence intervals, data leakage checks.
- External: sampling design, data collection quality, consent/privacy, domain validity.
- Correlation does not imply causation; the compiler should not claim otherwise.

**Three Fusion examples**
```fusion
// Level 1: statistical types
Dataset<Measurement<Length>> heights
Probability confidence = 0.95

// Level 2: analysis shorthand
sugar average of {dataset} : Mean(dataset)

// Level 3: analysis pipeline
Analysis report = analyze heights {
    removeMissing using ExplicitPolicy
    summarize mean, median, standardDeviation
    estimate confidenceInterval at 95<percent>
    check residuals
}
```

**Existing standards / what Fusion can learn**
- **R formula syntax**: concise model specification; learn readable formula notation, while keeping evaluation and data binding explicit.
- **Pandas / Apache Arrow**: tabular and columnar data models; learn schema-aware columns and efficient interchange.
- **JSON Schema / Frictionless Data**: data shape and tabular metadata validation.
- **W3C PROV**: provenance modelling; useful for tracking data lineage and transformations.

**Pitfalls**
- Sampling bias, confounding, multiple comparisons, and p-hacking.
- Missing data silently dropped.
- Leakage between training and test data.
- Confusing statistical significance with practical importance.
- Rounding intermediate results and reporting false precision.

### 3.4 Astronomy and astrophysics

**Customer vocabulary**
- Nouns: star, planet, galaxy, nebula, orbit, spectrum, luminosity, magnitude, redshift, distance, parallax, transit, exposure, observation, telescope, ephemeris.
- Verbs: observe, detect, image, track, calibrate, stack, subtract, fit, classify, measure, resolve, estimate.

**Units and value types**
- m, km, AU, pc, light-year, kg, solar mass, K, W, Jy, Hz, rad, arcsec, mag, seconds, days.
- Sky coordinates, coordinate frame, epoch, spectral band, exposure time, uncertainty, time standard.
- Precision is instrument- and observation-dependent; coordinate epoch and time standard must be explicit.

**Rules**
- Compile-time: coordinate types and frames; angular versus linear quantities; unit compatibility; valid spectral units.
- Runtime: calibration, astrometric transforms, uncertainty, image/spectrum processing, orbit fitting.
- External: instrument metadata, ephemerides, reference catalogues, observation conditions.
- An angle without a coordinate frame/epoch may be ambiguous.

**Three Fusion examples**
```fusion
// Level 1: astronomical quantities
Distance targetDistance = 4.2<pc>
Angle rightAscension = 12.5<hourAngle>

// Level 4: checked observation descriptor
Observation target = "object: M31; band: V; exposure: 120<s>"

// Level 3: observing plan
ObservationPlan night = observe {
    target M31
    exposure 3 times 120<s>
    record seeing and sky conditions
    calibrate with referenceStars
}
```

**Existing standards / what Fusion can learn**
- **FITS**: astronomy's self-describing data format for images, spectra, tables, and multidimensional arrays. Learn metadata-rich scientific data structures.
- **IAU standards**: astronomical constants, nomenclature, and coordinate conventions.
- **IVOA standards**: virtual observatory data access and metadata; learn interoperable query and data models.
- **NASA SPICE**: geometry and ephemeris data system; learn explicit frames, time systems, and kernels.

**Pitfalls**
- Coordinate frame, epoch, and time scale confusion.
- Apparent versus absolute magnitude; flux versus luminosity.
- Parallax and distance uncertainty.
- Instrument response, calibration, atmospheric effects.
- Mixing angular units and physical distances.

### 3.5 Earth science, geology, oceanography, and climate

**Customer vocabulary**
- Nouns: atmosphere, climate, weather, rainfall, temperature, pressure, humidity, wind, ocean current, watershed, aquifer, soil, sediment, rock, elevation, carbon flux.
- Verbs: monitor, sample, forecast, model, interpolate, map, erode, deposit, infiltrate, evaporate, precipitate, calibrate.

**Units and value types**
- °C, K, Pa, hPa, mm, m, m/s, kg/m³, %, W/m², ppm, mol/mol, time, latitude/longitude, elevation.
- Spatial grids, coordinate reference systems, vertical datums, time intervals, ensemble members, uncertainty.
- Precision depends on sensor, spatial resolution, temporal resolution, and model.

**Rules**
- Compile-time: coordinate reference system types; dimensional checks; spatial and temporal resolution metadata.
- Runtime: missing observations, interpolation validity, mass/energy balance, model stability, threshold events.
- External: sensor calibration, station metadata, authoritative geographic reference systems, climate model assumptions.
- Climate averages require defined period, baseline, and method.

**Three Fusion examples**
```fusion
// Level 1: environmental measurements
Rainfall dailyRain = 12.4<mm>
Temperature airTemp = 18.2<C>

// Level 4: checked station observation text
StationReading reading = "station: JHB01; rain: 12.4 mm; air: 18.2 C"

// Level 3: monitoring workflow
CatchmentStudy study = monitor catchment {
    sample rainfall daily
    measure streamFlow hourly
    calculate runoff and waterBalance
    report missing observations
}
```

**Existing standards / what Fusion can learn**
- **CF Conventions for NetCDF**: standard names, coordinates, units, and metadata for climate/forecast data. Learn self-describing arrays and coordinate semantics.
- **NetCDF**: array-oriented scientific data exchange.
- **OGC standards**: geospatial services and data models; learn coordinate reference systems and spatial interoperability.
- **WMO standards**: meteorological observations and exchange codes; learn controlled vocabularies and observation metadata.

**Pitfalls**
- Weather versus climate; instantaneous values versus period aggregates.
- Coordinate reference systems, datums, and map projections.
- Rainfall depth versus volume; wind speed versus direction.
- Missing data, sensor drift, and changing station locations.
- Baseline periods, model ensembles, and uncertainty.

### 3.6 Mathematics and numerical modelling (additional sub-domain)

**Customer vocabulary**
- Nouns: variable, function, equation, matrix, vector, scalar, derivative, integral, limit, constraint, solution, root, eigenvalue, norm, optimization, residual.
- Verbs: solve, simplify, differentiate, integrate, transform, factor, minimize, maximize, constrain, approximate, prove.

**Units and value types**
- Scalars, vectors, matrices, tensors, symbolic expressions, intervals, exact rationals, floating-point values, complex numbers.
- Precision may be exact, arbitrary precision, interval-bounded, or floating-point with tolerance.
- Units should compose through algebra.

**Rules**
- Compile-time: type and shape checking; exact symbolic simplification where feasible; dimensional analysis.
- Runtime: convergence, conditioning, overflow, numerical tolerance, solver termination.
- External: model assumptions, boundary conditions, proof review.
- A numerical approximation must not be silently presented as an exact result.

**Three Fusion examples**
```fusion
// Level 1: vector and matrix types
Vector<3, Length> position
Matrix<3, 3, Real> transform

// Level 2: mathematical shorthand
sugar derivative of {expression} by {variable} : Differentiate(expression, variable)

// Level 3: solve a constrained model
Solution result = solve {
    equation x + y == 10
    constraint x >= 0
    constraint y >= 0
    minimize cost(x, y)
}
```

**Existing standards / what Fusion can learn**
- **SMT-LIB**: standard language for satisfiability modulo theories; learn solver interoperability and precise logical semantics.
- **OpenMath / MathML**: machine-readable mathematical expressions; learn structured representation independent of visual notation.
- **IEEE 754**: floating-point arithmetic; learn explicit rounding modes, exceptional values, and reproducibility constraints.

**Pitfalls**
- Exact versus approximate arithmetic.
- Ill-conditioned problems and solver tolerances.
- Implicit assumptions about domains and units.
- Floating-point non-associativity.
- Confusing a solver result with a mathematical proof.

## 4. Biology and health sciences

### 4.1 Genetics and molecular biology

**Customer vocabulary**
- Nouns: gene, allele, chromosome, genome, DNA, RNA, nucleotide, codon, exon, intron, promoter, mutation, variant, transcript, protein, genotype.
- Verbs: sequence, transcribe, translate, replicate, splice, express, amplify, annotate, align, mutate, inherit, genotype.

**Units and value types**
- Base sequence symbols, sequence length in bases, genomic coordinates, read count, coverage depth, quality score, expression level.
- DNA/RNA alphabet, strand, reference assembly, transcript accession, coordinate system, variant nomenclature.
- Precision depends on sequencing technology, coverage, and quality metrics.

**Rules**
- Compile-time: alphabet validation (DNA IUPAC symbols, RNA alphabet); sequence type; coordinate bounds where reference length is known; strand and frame declarations.
- Runtime: sequence alignment, variant calling, translation, quality filtering, reference matching.
- External: reference genome version, sample identity, annotation database, laboratory provenance.
- A syntactically valid sequence is not proof of biological origin or function.

**Three Fusion examples**
```fusion
// Level 1: sequence types
DnaSequence gene = "ATGCGTTA"
RnaSequence transcript = "AUGCGUUA"

// Level 4: checked sequence text with a declared alphabet
DnaSequence promoter = "ACGTACGT"

// Level 3: analysis builder
GeneAnalysis analysis = geneAnalysis(gene) {
    transcribe to RNA
    translate using StandardGeneticCode
    annotate against referenceGenome
}
```

**Existing standards / what Fusion can learn**
- **FASTA**: simple sequence representation with identifier and sequence; learn checked text plus metadata conventions.
- **GenBank / INSDC**: sequence records with feature annotations and provenance; learn separation of sequence from annotation.
- **HGVS nomenclature**: standardized description of sequence variants; learn reference accession/version and coordinate-aware variant types.
- **GA4GH standards**: genomic data models and APIs; learn interoperable variant and read representations.

**Pitfalls**
- DNA versus RNA alphabet; ambiguous IUPAC bases.
- Reference assembly and transcript version omitted.
- Zero-based versus one-based coordinates; inclusive versus half-open intervals.
- Strand direction and coding frame.
- Sequence validity versus biological interpretation.

### 4.2 Bioinformatics and computational biology

**Customer vocabulary**
- Nouns: read, contig, scaffold, reference, alignment, variant, coverage, annotation, genome, transcriptome, protein, database, pipeline, sample, quality score, phylogeny.
- Verbs: trim, align, assemble, map, call, annotate, normalize, compare, cluster, classify, infer, filter.

**Units and value types**
- Base pairs, reads, coverage depth, Phred quality score, counts, percentages, coordinates, probability, time, memory, file format identifiers.
- Typed sequence records, sample metadata, reference versions, pipeline versions, provenance.
- Precision depends on sequencing platform and analysis pipeline.

**Rules**
- Compile-time: file/record type compatibility; required metadata; coordinate and alphabet constraints.
- Runtime: quality thresholds, alignment, contamination checks, sample consistency, pipeline execution.
- External: database versions, reference builds, curated annotations, validated pipeline parameters.
- Reproducibility requires tool versions, parameters, reference data, and input checksums.

**Three Fusion examples**
```fusion
// Level 1: typed bioinformatics records
SequenceReads reads = Fastq("sample_R1.fastq")
ReferenceGenome reference = Genome("GRCh38")

// Level 2: pipeline vocabulary
sugar align {reads} against {reference} : Align(reads, reference)

// Level 3: analysis pipeline
Pipeline variantPipeline = bioinformatics {
    trim reads
    align reads against reference
    call variants
    annotate variants using annotationDatabase
    save provenance and parameters
}
```

**Existing standards / what Fusion can learn**
- **FASTQ / SAM / BAM / CRAM / VCF**: common sequence-read, alignment, and variant formats. Learn explicit format schemas and coordinate conventions.
- **GA4GH**: standards for genomic data sharing and APIs.
- **MIxS**: minimum contextual metadata for samples and sequence data; learn required sample/environment/method metadata.
- **Workflow languages (CWL, Nextflow, WDL)**: reproducible pipelines; learn explicit inputs, outputs, dependencies, and execution environments.

**Pitfalls**
- Reference and annotation database versions drift.
- Coordinate conventions and strand handling.
- Batch effects, contamination, and sample swaps.
- Reproducibility gaps in software versions and parameters.
- Data privacy and governance for human genomic data.

### 4.3 Laboratory protocols and experimental methods

**Customer vocabulary**
- Nouns: sample, specimen, reagent, buffer, control, blank, standard, replicate, aliquot, dilution, concentration, incubation, temperature, instrument, protocol, result.
- Verbs: collect, label, aliquot, dilute, mix, incubate, centrifuge, calibrate, measure, record, discard, repeat.

**Units and value types**
- Volume, mass, concentration, temperature, time, speed, pH, absorbance, count, sample ID, batch/lot ID.
- Protocol version, reagent lot, instrument ID, calibration date, operator, sample provenance.
- Precision is method/instrument-specific; uncertainty and detection limits should be first-class metadata.

**Rules**
- Compile-time: required steps/fields; valid units; declared input/output sample types; incompatible step ordering where the protocol is formalized.
- Runtime: acceptable ranges, instrument status, sample identity, timing, control results, reagent expiry.
- External: approved SOP, institutional rules, instrument calibration, qualified operator.
- Protocol execution must record deviations; never silently rewrite what was performed.

**Three Fusion examples**
```fusion
// Level 1: typed lab values
Volume sampleVolume = 500<uL>
Temperature incubation = 37<C>

// Level 3: protocol builder
Protocol assay = protocol {
    label sample as sampleId
    add reagent buffer volume 500<uL>
    incubate at 37<C> for 20<min>
    record instrument and reagentLot
    record deviations
}

// Level 6: package the lab vocabulary and validated protocol schemas
import dsl com.fusion.lab.protocols
```

**Existing standards / what Fusion can learn**
- **MIAME**: minimum information needed to interpret and potentially reproduce microarray experiments; learn experiment design, sample relationships, raw/processed data, and protocol metadata.
- **MIxS**: sampling and sequencing context metadata.
- **ISA-Tab / ISA model**: investigation, study, assay metadata; learn structured experimental provenance.
- **SBS / ANSI SLAS microplate standards**: physical labware and plate-well conventions; useful typed coordinates and labware models.

**Pitfalls**
- Sample swaps and ambiguous labels.
- Reagent lot, expiry, and concentration omissions.
- Protocol version and deviations not recorded.
- Calibration and detection-limit omissions.
- Confusing technical replicates with biological replicates.

### 4.4 Ecology and environmental biology

**Customer vocabulary**
- Nouns: species, population, community, habitat, ecosystem, niche, abundance, density, biomass, diversity, transect, quadrat, plot, predator, prey, invasive species.
- Verbs: survey, sample, count, observe, classify, track, estimate, conserve, restore, monitor, compare.

**Units and value types**
- Individuals/area, biomass/area, species counts, percentage cover, area, distance, time, temperature, precipitation, coordinates.
- Taxonomic identifiers, observation confidence, sampling effort, habitat class, season.
- Precision depends on survey design, observer, sampling method, and detection probability.

**Rules**
- Compile-time: coordinate and area types; taxonomy identifier type; sampling unit consistency.
- Runtime: effort-standardized comparisons, detection probability, diversity calculations, population estimates.
- External: taxonomic authority, protected-species status, field observations, land access and permits.
- Absence of an observation is not proof of absence.

**Three Fusion examples**
```fusion
// Level 1: ecological measurements
Area plotArea = 100<m^2>
Count individuals = 23<organism>

// Level 2: field vocabulary
sugar record {species} in {plot} : Observation(species, plot)

// Level 3: survey plan
Survey wetland = survey {
    establish 10 quadrats of 1<m^2>
    record species and abundance
    record observer and sampling date
    calculate diversity with stated method
}
```

**Existing standards / what Fusion can learn**
- **Darwin Core**: biodiversity occurrence, taxon, location, and event data; learn stable field vocabularies and interoperable records.
- **Ecological Metadata Language (EML)**: metadata for ecological datasets; learn study design and data provenance.
- **MIxS**: environmental sample context for sequence datasets.
- **IUCN Red List categories**: conservation assessment vocabulary; categories require assessment criteria and evidence, not just a label.

**Pitfalls**
- Detection probability and sampling effort.
- Taxonomic synonymy and changing classifications.
- Seasonal and spatial variation.
- Counts versus abundance estimates.
- Coordinate accuracy and sensitive-species location governance.

### 4.5 Medicine and clinical data

**Customer vocabulary**
- Nouns: patient, encounter, history, symptom, sign, diagnosis, condition, observation, test, result, procedure, allergy, medication, clinician, referral, care plan.
- Verbs: assess, document, diagnose, observe, order, collect, report, refer, administer, monitor, discharge, follow up.

**Units and value types**
- Age, date/time, body measurements, vital signs, laboratory quantities, coded clinical concepts, encounter IDs, practitioner IDs.
- Use UCUM units for measurements; separate clinical concept codes from free text.
- Precision and reference intervals depend on the laboratory, method, population, and clinical context.

**Rules**
- Compile-time: required resource fields; typed clinical concepts; units; valid references between patient, encounter, observation, and order.
- Runtime: reference ranges, workflow status, duplicate records, required documentation, patient-specific validation.
- External: clinical judgement, current guidelines, lab-specific ranges, clinician authorization, privacy law.
- A compiler must not infer a diagnosis or declare a patient safe based only on a type check.

**Three Fusion examples**
```fusion
// Level 1: typed clinical observations
Observation<Temperature> temperature = 37.1<C>
Observation<HeartRate> pulse = 72<beats/min>

// Level 4: checked clinical code/value text
ClinicalCode finding = "SNOMEDCT:386661006"

// Level 3: encounter documentation
Encounter visit = encounter(patient) {
    record symptom reportedSymptom
    record temperature and pulse
    order laboratoryTest
    document clinician and timestamp
}
```

**Existing standards / what Fusion can learn**
- **HL7 FHIR**: modular resources and APIs for exchanging clinical/administrative health data. Learn resource boundaries, references, profiles, and validation.
- **SNOMED CT**: clinical terminology with concepts, descriptions, and relationships. Learn concept identity distinct from labels.
- **LOINC**: identifiers for laboratory and clinical observations; learn that a result needs a defined observation.
- **UCUM**: machine-readable units of measure; learn canonical unit representation.
- **openEHR**: clinical data models and archetypes; learn reusable clinical constraints and longitudinal records.

**Pitfalls**
- Same label can refer to different clinical concepts.
- Units and reference intervals differ by lab/method.
- Patient identity, time, and encounter linkage errors.
- Free text and coded concepts are not interchangeable.
- Clinical decision support needs validated evidence, governance, and human oversight.

### 4.6 Pharmacology and medication data

**Customer vocabulary**
- Nouns: medicine, active ingredient, formulation, strength, dose, dosage, route, frequency, duration, indication, contraindication, interaction, adverse reaction, prescription, administration, refill.
- Verbs: prescribe, dispense, administer, take, monitor, reconcile, discontinue, titrate, document, report.

**Units and value types**
- Mass, volume, amount, concentration, mass-per-body-mass, units, frequency, duration, route, formulation, strength.
- Distinguish product strength, prescribed dose, administered amount, and cumulative exposure.
- Use UCUM units; precision and allowed ranges are product-, population-, and jurisdiction-specific.

**Rules**
- Compile-time: dimensional checks; distinguish dose from concentration and product strength; route/formulation compatibility; typed frequency/duration.
- Runtime: patient-specific clinical checks, allergies, interactions, maximum limits, renal/hepatic considerations, duplicate therapy.
- External: authoritative product information, prescriber judgement, current formulary, regulatory status.
- The compiler should validate representation and declared constraints, not recommend a medication or generate an individualized treatment plan.

**Three Fusion examples**
```fusion
// Level 1: medication data types
MedicationProduct product
DoseUnit prescribedUnit
Duration courseDuration

// Level 4: checked product identifier text
ProductCode medicineCode = "ProductCode:example"

// Level 3: record an already-authorized medication order
MedicationOrder order = medicationOrder {
    reference product
    record prescribedDose
    record route and frequency
    record prescriber and authorization
}
```

**Existing standards / what Fusion can learn**
- **HL7 FHIR Medication, MedicationRequest, MedicationStatement, MedicationAdministration**: separate product, order, reported use, and actual administration. Learn lifecycle distinctions.
- **UCUM**: machine-readable units; important for safe unit representation.
- **WHO ATC/DDD**: drug classification and defined daily dose for utilization research; DDD is not a patient-specific prescribed dose.
- **IDMP (ISO identification of medicinal products)**: structured identification of medicinal products and related information.
- **RxNorm**: normalized clinical drug terminology in the US; learn ingredient/strength/dose-form relationships.

**Pitfalls**
- Product strength versus dose versus volume administered.
- mg versus microgram; decimal and unit transcription errors.
- Immediate-release versus modified-release formulations.
- Route, concentration, frequency, and duration are separate fields.
- Classification metrics such as DDD must not be mistaken for an individual instruction.

### 4.7 Public health and epidemiology (additional sub-domain)

**Customer vocabulary**
- Nouns: case, incidence, prevalence, exposure, cohort, outbreak, contact, risk factor, mortality, morbidity, surveillance, denominator, population, intervention, confidence interval.
- Verbs: report, notify, trace, investigate, sample, compare, estimate, stratify, monitor, prevent, evaluate.

**Units and value types**
- Counts, rates per population/time, proportions, person-time, dates, age bands, geography, case definitions, confidence intervals.
- Case definition version, reporting delay, population denominator, and data provenance.
- Precision depends on surveillance coverage and case ascertainment.

**Rules**
- Compile-time: numerator/denominator dimension checks; cohort and time-window types; case-definition schema.
- Runtime: deduplication, reporting delays, missingness, rate calculations, outbreak thresholds.
- External: public-health definitions, surveillance rules, privacy constraints, field investigation.
- A case count is not comparable without a defined case definition, population, and time period.

**Three Fusion examples**
```fusion
// Level 1: epidemiological quantities
CaseCount cases = 42<case>
Population denominator = 100000<person>

// Level 2: epidemiology vocabulary
sugar incidence of {cases} per {population} : Incidence(cases, population)

// Level 3: surveillance report
SurveillanceReport report = surveillance {
    use caseDefinition version "2026.1"
    count newCases during reportingPeriod
    use populationDenominator
    calculate incidence and uncertainty
}
```

**Existing standards / what Fusion can learn**
- **WHO ICD**: disease and health-condition classification; learn stable coded categories.
- **WHO ATC/DDD**: medicine-use classification for population-level drug utilization.
- **HL7 FHIR**: exchange of public-health and clinical data.
- **OMOP Common Data Model**: observational health data harmonization; learn common schema and vocabulary mapping.

**Pitfalls**
- Incidence versus prevalence.
- Changing case definitions and reporting delays.
- Denominator mismatch and population movement.
- Confounding, ascertainment bias, and privacy risk.
- Counts without uncertainty or context can mislead.

# 5. Consolidated sub-domain implementation priorities

The "first package" below is a proposed starting point for each sub-domain, not a claim that it should be built before Fusion's shared type and unit foundations.

| Domain | Sub-domain | Levels needed most | First DSL package to build | Why |
|---|---|---:|---|---|
| Financial | Banking and payments | 1, 2, 3, 6 | `Finance.Payments` | Typed money, payment lifecycle, identifiers, and message mapping are reusable foundations. |
| Financial | Accounting | 1, 2, 3, 6 | `Finance.Accounting` | Double-entry journal and immutable posting rules are broadly useful and testable. |
| Financial | Insurance | 1, 2, 3, 6 | `Finance.Insurance` | Policies, coverages, claims, and effective dates need strong domain types. |
| Financial | Trading and markets | 1, 2, 3, 6 | `Finance.Markets` | Order types, ticks, quantities, and lifecycle states benefit from typed vocabulary. |
| Financial | Payroll | 1, 2, 3, 6 | `Finance.Payroll` | Gross/net distinctions and effective-dated rule sets are common business needs. |
| Financial | Tax | 1, 2, 3, 6 | `Finance.Tax` | Jurisdiction- and tax-year-specific rules need versioned packages and explicit inputs. |
| Financial | Lending and loans | 1, 2, 3, 6 | `Finance.Lending` | Loan terms, rate conventions, and repayment schedules are naturally modelled as typed data/builders. |
| Engineering | Civil and structural | 1, 2, 3, 6 | `Engineering.Structures` | Dimensional analysis and material/load types offer immediate compile-time value. |
| Engineering | Electrical and electronics | 1, 2, 3, 5, 6 | `Engineering.Circuits` | Circuit connectivity and netlist notation may justify a grammar later. |
| Engineering | Mechanical | 1, 2, 3, 6 | `Engineering.Mechanics` | Units, tolerances, fits, and component interfaces are core reusable concepts. |
| Engineering | Control and embedded | 1, 2, 3, 5, 6 | `Engineering.Control` | State, timing, signal, and control-block syntax can be meaningfully domain-specific. |
| Engineering | Manufacturing | 1, 2, 3, 6 | `Engineering.Manufacturing` | BOMs, routings, work orders, traceability, and recipes map well to builders. |
| Engineering | Chemical/process | 1, 2, 3, 4, 5, 6 | `Engineering.Process` | Reaction text and process recipes are strong candidates for checked text and grammar. |
| Science | Physics | 1, 2, 3, 6 | `Science.Physics` | Dimensioned quantities and uncertainty provide value without a new grammar. |
| Science | Chemistry | 1, 2, 3, 4, 5, 6 | `Science.Chemistry` | Formula/reaction parsing and molecular notation justify checked text; optional reaction grammar. |
| Science | Statistics/data analysis | 1, 2, 3, 6 | `Science.Statistics` | Typed datasets, variables, distributions, and pipelines cover most use cases. |
| Science | Astronomy | 1, 2, 3, 4, 6 | `Science.Astronomy` | Coordinate/time metadata and observation builders are more important than custom syntax. |
| Science | Earth/climate | 1, 2, 3, 4, 6 | `Science.Earth` | Spatial/temporal coordinates and scientific data metadata are key. |
| Science | Mathematics/numerical modelling | 1, 2, 3, 5, 6 | `Science.Math` | Formula notation and constraints may justify grammar extensions, but exact semantics matter. |
| Biology | Genetics/molecular biology | 1, 2, 4, 6 | `Biology.Genetics` | Sequence alphabets, reference identifiers, and variant notation are ideal checked-text targets. |
| Biology | Bioinformatics | 1, 2, 3, 4, 6 | `Biology.Bioinformatics` | Typed file records and reproducible pipelines deliver value. |
| Biology | Lab protocols | 1, 2, 3, 6 | `Biology.Laboratory` | Typed units, samples, provenance, and protocol builders are immediately useful. |
| Biology | Ecology | 1, 2, 3, 6 | `Biology.Ecology` | Sampling, taxonomy, spatial data, and observation types are the core. |
| Biology | Medicine/clinical | 1, 2, 3, 4, 6 | `Health.Clinical` | Clinical codes, observations, units, and resource constraints need strong typing. |
| Biology | Pharmacology | 1, 2, 3, 4, 6 | `Health.MedicationData` | Product/dose/route distinctions and units are critical; keep clinical decisions external. |
| Biology | Public health/epidemiology | 1, 2, 3, 6 | `Health.Epidemiology` | Case definitions, denominators, time windows, and rates are well suited to typed builders. |

# 6. Recommended shared Fusion foundations

These are cross-domain language capabilities suggested by the research. They are not new domain-specific decisions.

1. **Dimensioned quantities**
   - Type-level dimensions, unit conversion, derived units, and compile-time dimensional checking.
   - Distinguish absolute temperatures from temperature intervals.
   - Prevent implicit conversion between semantically different quantities that share dimensions.

2. **Precision-aware numeric types**
   - Fixed decimal, integer minor units, arbitrary precision, floating point, rational, interval, and measured value.
   - Explicit rounding mode and rounding boundary.
   - Preserve measurement uncertainty and significant-figure metadata where needed.

3. **Time and calendar types**
   - `Instant`, `LocalDate`, `LocalTime`, `ZonedDateTime`, `Duration`, `Period`, `TimeRange`.
   - Explicit timezone and calendar conventions.
   - Domain-specific calendars (banking, trading, payroll, laboratory) as packages.

4. **Validated domain types**
   - Constructor invariants and checked parsing for codes, identifiers, formulas, sequences, and structured text.
   - Distinguish syntactic validity from semantic validity and external verification.

5. **Builder blocks with validation**
   - A builder should validate required fields and internal invariants at block close.
   - Support compile-time balance checks when all relevant values are static.
   - For dynamic values, produce a validated result or a typed validation error at runtime.

6. **Rule-set and reference-data versioning**
   - Explicit package/rule-set version, effective date, jurisdiction, source, and checksum.
   - No implicit online updates during compilation or execution.
   - Reproducible builds should pin package versions and reference data.

7. **Provenance and audit**
   - Optional standard metadata for source, instrument, operator, timestamp, method, calibration, and transformation history.
   - Immutable event records where the domain requires auditability.

8. **Interoperability adapters**
   - Import/export adapters for ISO 20022, XBRL, FHIR, FASTA, VCF, FITS, NetCDF, Modelica, and other established formats.
   - Keep the internal Fusion model distinct from each external wire format.

# 7. Compile-time / runtime / external validation matrix

| Domain rule | Compile-time possible? | Runtime needed? | External dependency? |
|---|---|---|---|
| Money currency compatibility | Yes | Sometimes | Currency metadata/version |
| Journal debits equal credits | Yes, if values static | Yes, if dynamic | No for arithmetic; audit evidence is external |
| Payment account has sufficient funds | No | Yes | Usually |
| Tax bracket calculation | Partly, with fixed rules and inputs | Usually | Current jurisdiction rule set |
| Unit dimensional compatibility | Yes | No, if statically typed | Unit definitions/version |
| Structural load safety | Only partial dimensional/constraint checks | Yes | Codes, materials, site data, professional review |
| Reaction element/charge balance | Yes, for parsed known formulas | Sometimes | Reaction identity/data |
| DNA alphabet validity | Yes | No, if literal text | Reference genome for biological meaning |
| Variant reference match | Sometimes | Usually | Reference assembly/database |
| Clinical measurement unit compatibility | Yes | Sometimes | Lab ranges and clinical context |
| Medication order dimensional consistency | Yes | Yes for patient-specific checks | Authoritative product data and clinician |
| Ecological count/rate arithmetic | Yes | Yes for sampling model | Field observations and taxonomy |
| Statistical model assumptions | Limited | Yes | Study design and domain knowledge |

# 8. Suggested implementation sequence

```text
- Shared foundations
  - Dimensioned quantities and unit registry
  - Money and fixed-decimal arithmetic
  - Date/time/calendar types
  - Checked text and validation error model
  - Package/rule-set versioning and provenance

- First demonstration packages
  - Finance.Accounting
    - Journal builder
    - Debit/credit balance invariant
    - Account types and currency-aware postings
  - Science.Physics
    - Dimensioned values
    - Derived units
    - Vector and uncertainty types
  - Biology.Genetics
    - DNA/RNA checked text
    - FASTA import/export
    - Reference-aware coordinates

- Second wave
  - Finance.Payments and Finance.Tax
  - Engineering.Mechanics and Engineering.Control
  - Science.Chemistry and Science.Statistics
  - Biology.Laboratory and Biology.Bioinformatics

- Later / specialised
  - Dedicated grammars for reaction notation, circuit descriptions, control logic, and selected mathematical notation
  - Standards adapters and domain-specific validation engines
```

# 9. Sources and standards

The links below are primary or standards-body sources where available. Some standards are paywalled; the public landing page is linked rather than reproducing the standard text. A named standard may have multiple editions and jurisdictional profiles; an implementation must pin the edition it supports.

## Finance
- [ISO 20022 — Financial services messaging standard](https://www.iso.org/standard/20022-1)
- [ISO 4217 — Currency codes](https://www.iso.org/iso-4217-currency-codes.html)
- [XBRL International — The standard for reporting](https://www.xbrl.org/the-standard/what/the-standard-for-reporting/)
- [XBRL International — How the standard works](https://www.xbrl.org/the-standard/what/how-the-xbrl-standard-works/)
- [FpML — The standard](https://www.fpml.org/the_standard/)
- [FpML — What is FpML?](https://www.fpml.org/about/what-is-fpml/)
- [FIX Trading Community — FIX Protocol](https://fixtrading.org/standards/fix-protocol/)
- [IFRS — IAS 12 Income Taxes](https://www.ifrs.org/issued-standards/list-of-standards/ias-12-income-taxes/)
- [EIOPA — Solvency II](https://www.eiopa.europa.eu/browse/regulation-and-policy/solvency-ii_en)
- [OECD — Tax](https://www.oecd.org/tax/)

## Engineering
- [ISO 80000-1 — Quantities and units: General](https://www.iso.org/standard/76921.html)
- [Modelica Association — Language](https://modelica.org/projects/language/)
- [Modelica Language Specification](https://specification.modelica.org/maint/3.7/MLS.html)
- [OMG — SysML](https://www.omg.org/sysml/)
- [OMG — SysML v2](https://www.omg.org/sysml/sysmlv2/)
- [IEEE — SystemVerilog / IEEE 1800-2023](https://standards.ieee.org/ieee/1800/7743/)
- [IEC — 61131-3:2025 programmable controller languages](https://webstore.iec.ch/en/publication/68533)
- [ISA — ISA-88 batch control](https://www.isa.org/standards/isa-88-series-of-standards)
- [ASME — Y14 standards, including GD&T](https://www.asme.org/codes-standards/y14-standards)

## Science
- [BIPM — The International System of Units (SI)](https://www.bipm.org/en/publications/si-brochure)
- [NIST — CODATA fundamental physical constants](https://www.nist.gov/programs-projects/codata-values-fundamental-physical-constants)
- [IUPAC — Compendium of Chemical Terminology (Gold Book)](https://goldbook.iupac.org/)
- [IUPAC — Stoichiometry](https://goldbook.iupac.org/terms/view/S06026)
- [NASA — FITS standard and documentation](https://science.data.nasa.gov/fits/documentation/standard)
- [NASA — FITS overview](https://science.data.nasa.gov/fits)
- [CF Conventions](https://cfconventions.org/)
- [Unidata — NetCDF](https://www.unidata.ucar.edu/software/netcdf/)
- [International Virtual Observatory Alliance](https://www.ivoa.net/)

## Biology and health
- [NCBI — FASTA format for nucleotide sequences](https://www.ncbi.nlm.nih.gov/genbank/fastaformat/)
- [NCBI — GenBank submission guidance](https://submit.ncbi.nlm.nih.gov/help/genbank/)
- [HGVS — Variant nomenclature](https://hgvs-nomenclature.org/stable/)
- [Genomics Standards Consortium — MIxS](https://www.gensc.org/pages/standards-intro.html)
- [SBML — Systems Biology Markup Language](https://sbml.org/)
- [HL7 — FHIR overview](https://healthit.gov/interoperability/investments/fhir/)
- [SNOMED CT — Overview](https://www.snomed.org/what-is-snomed-ct)
- [FDA — Units of Measure / UCUM](https://www.fda.gov/industry/structured-product-labeling-resources/units-measure)
- [WHO — ATC/DDD classification](https://www.who.int/standards/classifications/other-classifications/the-anatomical-therapeutic-chemical-classification-system-with-defined-daily-doses)
- [FGED — MIAME](https://www.fged.org/projects/miame)
- [Darwin Core](https://dwc.tdwg.org/)
- [Ecological Metadata Language](https://eml.ecoinformatics.org/)
- [openEHR specifications](https://specifications.openehr.org/)

## Additional general references
- [IEEE 754 floating-point arithmetic overview](https://standards.ieee.org/ieee/754/6210/)
- [SMT-LIB](https://smt-lib.org/)
- [OpenMath](https://www.openmath.org/)
- [Common Workflow Language](https://www.commonwl.org/)
- [Nextflow documentation](https://www.nextflow.io/docs/latest/)
- [W3C PROV](https://www.w3.org/TR/prov-overview/)
