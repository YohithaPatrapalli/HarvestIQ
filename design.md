# HarvestIQ -- Design Document (Draft for Client Review)

**Client:** Kolar Fresh Agro Aggregators Private Limited, Kolar\
**Project:** Tomato Sourcing and Price Analytics\
**Document status:** Initial design draft -- pending validation of all
source files and client confirmation\
**Prepared for:** HarvestIQ project team

------------------------------------------------------------------------

## 1. Purpose

The purpose of this project is to analyze tomato sourcing and trading
data and help the client understand the actual margin earned per
kilogram after accounting for rejected quantity and applicable costs.
The analysis will also compare the client's trade prices with relevant
Kolar market prices.

## 2. Source Data

The following sources have been identified from the project materials:

1.  **Client trade files:** Twelve separate monthly Excel files for 2026
    (January to December, as indicated by the file naming pattern). The
    January file inspected is named `KFA_trades_2026_01`.
2.  **Business Requirements Document (BRD):** Describes the business
    problem, objectives, scope, users, requirements, assumptions,
    dependencies, acceptance and working practices.
3.  **Client report format:** Weekly Margin Sheet with fields including
    Buyer, KG Sold, Average Sale, Average Cost, Rejection and Margin per
    KG.
4.  **Public market data:** Kolar market prices from Agmarknet, as
    specified by the client. The exact market, commodity, variety/grade,
    date range and price unit must be confirmed before comparison.

## 3. Observed Trade File Structure

The January workbook was inspected at a column-heading level. The fields
reported/visible include:

-   Transaction number (`TXN_NO`)
-   Transaction date (`TXN_DATE`)
-   Transaction type (`TYPE`)
-   Party code (`PARTY_CODE`)
-   Party name (`PARTY_NAME`)
-   Mobile (`MOBILE`)
-   Village (`VILLAGE`)
-   Variety (`VARIETY`)
-   Grade (`GRADE`)
-   Quality (`QUALITY`)
-   Quantity (`QTY`)
-   Unit (`UNIT`)
-   Rate (`RATE`)
-   Amount (`AMOUNT`)
-   Market (`MARKET`)
-   Payment date (`PAY_DATE`)
-   Remarks (`REMARKS`)
-   Rejection-related field(s)
-   Truck number (`TRUCK_NO`)

The exact spelling and full names of all headers, and whether all twelve
monthly files use the same schema, must be verified from the workbooks.

## 4. Proposed Data Flow

1.  Preserve the original monthly Excel files as read-only source files.
2.  Inventory all twelve files and verify their month, filename, row
    count, worksheet names and column headings.
3.  Load the monthly files into a consistent staging structure.
4.  Standardize column names, date formats, numeric types and units only
    after confirming the source meaning.
5.  Profile missing values, duplicate transaction numbers, invalid
    values and inconsistent categories.
6.  Validate quantity, rate, amount and rejection fields against the
    client's business rules.
7.  Prepare clean transaction and market-price tables.
8.  Calculate agreed margin and rejection measures.
9.  Produce the weekly margin report and dashboard for client review.

## 5. Proposed Data Cleaning and Validation Plan

The January file has been initially inspected. Blank values were
observed in several fields, including Party Code and optional/contact or
logistics fields. No source values have been deleted, filled or
overwritten during this initial inspection.

  -----------------------------------------------------------------------
  Field / area            Planned check           Proposed handling
  ----------------------- ----------------------- -----------------------
  `TXN_NO`                Missing and duplicate   Investigate duplicates;
                          transaction numbers     do not remove without
                                                  confirming whether they
                                                  are valid separate
                                                  records.

  `TXN_DATE`              Missing or invalid      Confirm with
                          dates; date consistency source/client;
                          across files            standardize only after
                                                  validation.

  `TYPE`                  Blank or unexpected     Confirm allowed values
                          transaction types       and meanings with
                                                  client.

  `PARTY_CODE`            Blank codes where party Retain records; map
                          name is present         only using an approved
                                                  party master or client
                                                  confirmation.

  `PARTY_NAME`            Missing or inconsistent Review against an
                          names                   approved master if
                                                  available.

  `MOBILE`, `VILLAGE`     Missing                 Treat as potentially
                          contact/location        optional; do not invent
                          details                 or fill values.
                                                  Restrict access to
                                                  personal data.

  `VARIETY`, `GRADE`,     Missing or inconsistent Confirm definitions and
  `QUALITY`               categories/values       standard categories
                                                  with client before
                                                  standardizing.

  `QTY`, `UNIT`           Missing/invalid         Confirm conversion
                          quantities and mixed    rules, including crate
                          units (e.g. KG, QTL,    weight, before
                          crates)                 converting to
                                                  kilograms.

  `RATE`, `AMOUNT`        Missing/non-numeric     Validate rate basis and
                          values and arithmetic   amount formula with
                          consistency             client; do not infer
                                                  missing values.

  `MARKET`                Missing or inconsistent Confirm approved market
                          market names            names; retain
                                                  unresolved values for
                                                  review.

  `PAY_DATE`, `REMARKS`,  Missing values          Retain blanks unless
  `TRUCK_NO`                                      the field is required
                                                  for a specific
                                                  analysis.

  Rejection field(s)      Missing values, numeric Confirm whether values
                          values, percentages and represent quantity,
                          reason labels           percentage, fee or
                                                  reason; do not combine
                                                  until meaning is
                                                  confirmed.
  -----------------------------------------------------------------------

**Important:** The above is a proposed validation plan, not a statement
that all twelve files have been cleaned. Full profiling is pending.

## 6. Proposed Data Tables

The final table design will depend on the verified source structure and
client confirmation. The initial proposed logical tables are:

-   **Trade Transactions:** transaction ID, date, type, party, variety,
    grade, quality, quantity, unit, rate, amount and market.
-   **Rejection Details:** transaction ID, rejected quantity/value,
    rejection reason and any rejection fee, where available and clearly
    defined.
-   **Market Prices:** market, date, commodity, variety/grade, price,
    unit and source reference from Agmarknet.
-   **Party Reference (if supplied):** party code and approved party
    name. Personal contact fields should be excluded from analytical
    outputs unless necessary and authorized.
-   **Calendar/Date Reference:** date and reporting week, if required
    for weekly reporting.

## 7. Proposed Measures and Business Logic

The client has requested actual margin per kilogram after rejection. The
following measures are proposed, subject to client approval:

-   Total purchased quantity (kg)
-   Total sold quantity (kg)
-   Rejected quantity (kg) and rejection percentage
-   Average purchase cost per kg
-   Average sale value per kg
-   Freight/transport cost per kg, if available
-   Net margin per kg
-   Weekly margin by buyer
-   Trade price compared with relevant Kolar market price

A final margin formula cannot be confirmed until the client clarifies
the transaction types, quantity basis, crate-to-kg conversion, treatment
of rejection, freight and other costs, and whether `AMOUNT` includes or
excludes fees/taxes.

## 8. Weekly Report and Dashboard

The proposed weekly report will follow the client's Weekly Margin Sheet
format:

-   Buyer
-   KG Sold
-   Average Sale
-   Average Cost
-   Rejection
-   Margin per KG

The dashboard may include weekly trends, buyer-level margin, rejection
analysis, variety/grade comparisons and market-price comparison, subject
to available and validated data.

## 9. Data Quality Checks

Before publishing results, the team will:

1.  Check that all expected monthly files are received.
2.  Compare column headings and data types across months.
3.  Check missing and duplicate transaction identifiers.
4.  Validate dates, quantities, units, rates and amounts.
5.  Verify unit conversions using client-approved rules.
6.  Reconcile purchase, sale and rejection quantities where the business
    process permits.
7.  Check that market-price comparisons use matching dates, units,
    variety and grade where available.
8.  Record unresolved exceptions for client review.

## 10. Open Questions for Client Approval

The following points require confirmation before final calculations and
dashboard development:

1.  What does each `TYPE` value mean (purchase, sale, dispatch or
    another transaction type)?
2.  What is the exact meaning and unit of each rejection field? Are
    values quantities, percentages, fees or reason codes?
3.  What is the approved conversion from crates and quintals to
    kilograms? Is crate weight fixed or variable?
4.  Does `RATE` represent price per kg, crate, quintal or another unit
    for each transaction type?
5.  How should `AMOUNT` be calculated, and does it include freight,
    rejection fees, taxes or other charges?
6.  Which costs must be included to calculate "actual margin per kg,"
    including freight and handling?
7.  How should rejected quantity be treated in the margin calculation,
    and what is the denominator for margin per kg?
8.  Which Agmarknet market, commodity, variety/grade and price field
    should be used for comparison?
9.  What should be done when party code, variety, grade, market, rate or
    amount is missing?
10. Should the weekly report be grouped by transaction date, sale date,
    payment date or another agreed date?

## 11. Assumptions and Dependencies

-   Original client files will be retained unchanged.
-   All twelve monthly files and the relevant report template will be
    made available to the project team.
-   The client will confirm business definitions, conversion rules and
    cost treatment.
-   Agmarknet data will be selected using client-approved market and
    commodity filters.
-   Final measures and outputs depend on data completeness and client
    approval.

## 12. Approval and Status

This document is an initial design draft prepared from the project
information and the January workbook structure described during initial
inspection. It is **not yet a final approved design**. The team should
review it, validate all twelve monthly files, resolve the open questions
with the client, and obtain client approval before proceeding beyond the
first data slice.
