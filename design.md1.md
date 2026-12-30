# HarvestIQ – Design Document

## Tomato Sourcing and Price Analytics

**Client:** Kolar Fresh Agro Aggregators Private Limited, Kolar  
**Document status:** Revised draft – submitted for client review; approval pending  
**Version:** 0.2  
**Revision note:** Updated to include the seven client comments received on 30 December 2026.

\---

## 1\. Purpose

This document describes the proposed data flow, logical tables, business measures, and validation checks for the HarvestIQ tomato sourcing and price analytics project.

The key business question is:

> What do we really make per kilogram after rejection?

The design supports a weekly margin view for Finance and management, including rejection impact and price comparisons. This is a revised draft and remains subject to client approval.

## 2\. Source files and inputs

The project inputs identified so far are:

1. Twelve monthly client trade workbooks for 2026.
2. Business Requirements document.
3. Client Weekly Margin Sheet / report format.
4. Kolar market price information from Agmarknet.

The monthly workbooks are expected to contain transaction-level fields such as `TXN\_NO`, `TXN\_DATE`, `TYPE`, `PARTY\_CODE`, `PARTY\_NAME`, `MOBILE`, `VILLAGE`, `VARIETY`, `GRADE`, `QUALITY`, `QTY`, `UNIT`, `RATE`, `AMOUNT`, `MARKET`, `PAY\_DATE`, `REMARKS`, rejection-related fields, and `TRUCK\_NO`.

Exact source column names and mappings will be checked against every monthly workbook. No client transaction-level data is included in this document.

## 3\. Data flow

1. Preserve each original monthly workbook unchanged in the raw/source area.
2. Load every monthly file and capture its source filename, reporting month, and source row number.
3. Standardise column names and data types in a staging layer without discarding source values.
4. Validate transaction identifiers, dates, quantities, units, rates, amounts, grades, collection points, and rejection fields.
5. Apply the client-confirmed rejection unit rule and the other business rules in Section 6.
6. Record missing, invalid, or ambiguous values in a data-quality issue log. Do not invent or silently impute business values.
7. Create the transaction, rejection, market-price, and reference outputs described below.
8. Calculate the approved measures and prepare the weekly margin output.
9. Reconcile source row counts to output row counts, including rows held aside or flagged for review.
10. Obtain client approval before proceeding beyond the first validated data slice.

## 4\. Proposed logical tables

These are proposed logical structures; they are not a claim that the tables have already been built.

### 4.1 TradeTransactions

One row per source transaction line, retaining source filename and source row number. Candidate fields include transaction number/date/type, party details, collection point, variety, grade, quality, quantity/unit, rate, amount, market, payment date, rejection details, truck number, and processing status.

### 4.2 RejectionDetails

One row per transaction line or rejection record, linked to the source transaction. Include the original rejection value, interpreted unit (`percent` or `crates`), calculated rejected quantity where supported, and any unresolved conversion or validation flag.

### 4.3 MarketPrices

Agmarknet observations including market, commodity/variety, observation date, unit, and available price fields. Keep the Kolar maximum price used for comparison with the modern trade price.

### 4.4 GradeShares

Daily grade shares by collection point, calculated from that collection point's purchases for the same day. These shares are used to allocate mixed-grade truck quantities as described in Section 6.6.

### 4.5 Calendar and Reference tables

A calendar table supports daily, weekly, and monthly reporting. Approved reference tables may include unit conversions, collection points, grade labels, and party details where reliable client masters are available.

## 5\. Measures and margin calculation

The weekly margin output will include Buyer, KG Sold, Average Sale, Average Cost, Rejection, and Margin per kg.

### 5.1 Quantity and rejection

* Convert transaction quantity to kilograms only using an approved unit-conversion rule.
* Interpret rejection values using the client rule in Section 6.1.
* Where rejection is recorded as a percentage, calculate rejected quantity as eligible received quantity multiplied by the rejection percentage divided by 100.
* Where rejection is recorded in crates, convert crates to kilograms only if an approved crate-to-kg conversion or actual crate weight is available. Otherwise flag the quantity as unresolved; do not assume a crate weight.
* Calculate accepted quantity as eligible received quantity less the calculated rejected quantity, where the required inputs are available.

### 5.2 Margin per kg after rejection

Rejection must be an explicit input to the margin calculation, not merely displayed as a separate price-per-kg statistic.

The proposed calculation structure is:

**Net margin per kg after rejection = (net sales value − purchase cost − rejection-related loss/costs − applicable commission/fees) ÷ accepted quantity in kg**

The exact treatment of rejection-related loss/costs, sales value, purchase cost, commission/fees, and the denominator must follow the approved client definitions and available source fields. If a required component is missing or its meaning is not confirmed, flag the result rather than presenting an unsupported margin. Do not subtract rejection twice if the approved purchase-cost or sales-value field already includes its impact.

### 5.3 Average sale and average cost

* Average sale price per kg = approved sales value divided by approved sales quantity in kg.
* Average cost per kg = approved purchase cost divided by approved purchased quantity in kg.
* Show the rejection rate/quantity alongside the margin so the effect can be reviewed.

## 6\. Client-confirmed business rules

### 6.1 Rejection unit rule

Use the original rejection value to determine its unit:

* If the value is **15 or less**, interpret it as a **percentage**.
* If the value is **above 15**, interpret it as a **number of crates**.

Retain the original value and the interpreted unit in the processed data. Add a validation check to confirm that the rule is applied consistently. Values that are blank, non-numeric, or otherwise ambiguous must be flagged for review. For crate-based rejection, do not convert crates to kilograms without an approved crate weight/conversion.

### 6.2 Modern trade price comparison

Compare the modern trade price with the **Kolar maximum price** for the matching date and, where available, matching commodity/variety and unit. Convert to a common approved unit before comparison. Report the absolute difference and percentage difference:

* Difference = modern trade price − Kolar maximum price.
* Percentage difference = difference ÷ Kolar maximum price × 100, when the maximum price is non-zero.

If a matching Kolar observation is unavailable, flag the comparison as unavailable rather than substituting another market or date without approval.

### 6.3 Crate deposit

The BRD Section 5.2 identifies crate deposit as out of scope for the current release. Although the client mentioned ₹100 per crate as a refundable deposit held until the crate is returned, it will not be included in the current margin calculation until the scope is clarified and confirmed in writing by the client and project team. If approved for a future release, it must be recorded separately from product price, purchase rate, and sales rate.

### 6.4 Brand names

Standardise all brand-name values to **Hybrid**, as instructed by the client. Preserve the original source value in the raw layer for traceability and record the standardised value in the processed output.

### 6.5 Mixed-grade truck allocation

For a truck containing mixed grades, split the truck quantity using the grade shares of that day's purchases at the **same collection point**.

For each collection point and date:

**Grade share = purchase quantity for that grade ÷ total purchase quantity across grades at that collection point on that date.**

**Allocated mixed-grade truck quantity = total mixed-grade truck quantity × the relevant grade share.**

Use a common approved quantity unit. If same-day purchase shares are missing, zero, or cannot be matched to the collection point, flag the allocation for review; do not use shares from another day or collection point.

### 6.6 Source-to-output row accountability

Every source row must be accounted for in the processing output. Retain a source filename and source row identifier, and assign each row a clear status such as processed, duplicate/possible duplicate, invalid, or held for review. Reconcile row counts from each source file through staging to final output, and report counts by status. No row should disappear silently during cleaning or transformation.

### 6.7 Decision log

Record every assumption that is not explicitly stated in the Business Requirements or confirmed by the client. Each entry should include the decision/assumption, reason, affected fields or measures, date, owner, and whether client confirmation is still required. Do not treat an assumption as a client-approved rule.

## 7\. Weekly report / dashboard

The weekly report is intended for Finance and the CEO and will include:

* Buyer
* KG sold
* Average sale price per kg
* Average cost per kg
* Rejection rate and/or rejection quantity, with the interpreted unit visible
* Net margin per kg after rejection
* Modern trade price compared with Kolar maximum price, where a valid match exists
* Data-quality or unresolved-rule flags where relevant

The report will identify its reporting period, units, calculation definitions, and any limitations.

## 8\. Data-quality and validation checks

1. **File completeness:** confirm that all twelve expected monthly files are present.
2. **Schema consistency:** compare columns and data types across all monthly files.
3. **Row accountability:** reconcile source, staging, and output row counts for every file; account for processed, duplicate, invalid, and held rows.
4. **Transaction identifiers:** flag blank and duplicate transaction numbers; do not remove possible valid duplicate lines without review.
5. **Dates:** validate transaction and payment dates.
6. **Quantity and unit:** validate numeric quantities and approved units; do not combine KG and QTL without an approved conversion.
7. **Rate and amount:** validate numeric values and reconcile amount against quantity and rate where the business rule supports it.
8. **Rejection unit rule:** verify that values ≤15 are classified as percent and values >15 as crates; flag blanks and non-numeric values.
9. **Rejection calculation:** check that percentage-based rejected quantity is calculated from the eligible quantity and that crate-based values are not converted without an approved crate weight.
10. **Modern trade comparison:** verify date, Kolar market, commodity/variety, and unit matching; flag missing or zero comparison values.
11. **Crate deposit:** verify ₹100 per crate is recorded separately from product price and that returned/outstanding status is not mixed into price.
12. **Brand standardisation:** verify that processed brand-name values are standardised to Hybrid while original values remain traceable.
13. **Mixed-grade allocation:** verify that grade shares total 100% (subject to rounding) for each collection point/date and that allocated quantities reconcile to the truck quantity.
14. **Missing values:** profile blanks by column and flag missing business-critical values; do not guess missing values.
15. **Output reconciliation:** compare key quantities and values with source totals and document all differences.
16. **Source row count reconciliation:** Every source row must be accounted for in the final output. The source row count must match the total of processed, duplicate, invalid, and pending-review rows. Any mismatch must be investigated and documented.

## 9\. Open points and dependencies

The following items require source-data confirmation or client/team agreement before final implementation:

1. The exact source fields for modern trade price, Kolar maximum price, collection point, crate returns/deposits, and brand name.
2. The approved crate-to-kg conversion or actual crate weight, if crate-based rejection must be expressed in kilograms.
3. The approved definitions and source fields for net sales value, purchase cost, rejection-related loss/costs, commission/fees, and accepted-quantity denominator in the margin formula.
4. The approved unit conversions, including KG and QTL.
5. Handling of missing or unmatched same-day grade shares and missing market-price observations.
6. The accepted treatment of duplicate transaction numbers and rows held for review.
7. A total of 1,266 purchase rows have blank MARKET values. Therefore, collection-point-wise margin cannot be calculated accurately from the available data. Any allocation of sales to collection points will require client approval and must be clearly labelled as an estimate.
8. Sales split/allocation rules require client approval before implementation.

## 10\. Risks and Limitations

* A total of 1,266 purchase rows have blank MARKET values. Therefore, collection-point-wise margin cannot be calculated accurately from the available data.
* Any allocation of sales to collection points will require client approval and must be clearly labelled as an estimate.
* sCrate deposit is out of scope as per BRD section 5.2 and will be excluded from the current margin calculation until written clarification is received.

## 11\. Approval and status

**Current status:** This revision incorporates the seven requested design changes.

This revision incorporates the client-requested design changes and team review comments. Remaining assumptions, data limitations, and unresolved scope items will be recorded in the decision log and raised for confirmation.

