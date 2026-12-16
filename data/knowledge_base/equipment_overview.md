# Industrial Gas Analyzer Equipment Overview

Document ID: EQ-001
Version: 1.0
Classification: Synthetic demonstration documentation

## Purpose

This document describes the gas analyzers monitored by the
Industrial Operations AI system.

All equipment specifications and procedures in this knowledge
base are fictional and intended for software demonstration only.

## Equipment Inventory

| Equipment ID | Name | Location |
|---|---|---|
| GAS-101 | Gas Analyzer 1 | Process Line A |
| GAS-102 | Gas Analyzer 2 | Process Line B |
| GAS-103 | Gas Analyzer 3 | Process Line C |
| GAS-104 | Gas Analyzer 4 | Process Line D |

## Monitored Parameters

Each gas analyzer records the following operational parameters:

- Temperature, expressed in degrees Celsius (°C).
- Absolute pressure, expressed in kilopascals (kPa).
- Measurement timestamp, recorded in UTC.

## Nominal Operating Conditions

For this demonstration system, the nominal operating ranges are:

- Temperature: 20 to 30 °C.
- Pressure: 95 to 105 kPa.

Measurements outside these ranges require further investigation.

## Equipment Status Definitions

### Online

The equipment is operational and available for monitoring.

### Warning

The equipment requires investigation due to a potential
operational issue or abnormal measurement.

A warning status does not necessarily indicate equipment failure.

### Offline

The equipment is unavailable for normal operation.

Historical measurements may remain accessible, but they must
not be interpreted as live operating conditions.

## Investigation Guidelines

An equipment investigation should consider:

1. Current equipment status.
2. Latest recorded measurements.
3. Measurement timestamps.
4. Historical measurement statistics.
5. Relevant troubleshooting documentation.

Equipment status alone is insufficient to establish the root
cause of an operational issue.