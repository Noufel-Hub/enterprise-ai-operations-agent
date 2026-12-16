# Industrial Incident Classification and Escalation

Document ID: IE-005
Version: 1.0
Classification: Synthetic demonstration documentation

## Purpose

This document defines fictional incident classification
and escalation rules for the industrial operations
demonstration system.

It is not an approved real-world emergency procedure.

## Incident Severity Levels

### Level 1 - Advisory

Equipment is online and measurements are within nominal
operating ranges, but a minor concern has been identified.

Recommended action: Document the observation and continue
routine monitoring.

### Level 2 - Warning

Equipment reports a warning status or a measurement
outside the nominal operating range.

Recommended action: Investigate the available measurements,
review relevant troubleshooting documentation, and notify
the maintenance team.

### Level 3 - Critical

Equipment is unexpectedly offline, multiple abnormal
conditions are observed, or a potentially serious
operational issue has been identified.

Recommended action: Promptly escalate to the responsible
operations supervisor for human assessment.

## Incident Reporting Procedure INC-09

An incident report must contain:

1. Equipment identification and location.
2. Current recorded equipment status.
3. Latest available measurements and timestamps.
4. Comparison against nominal operating ranges.
5. Relevant historical measurement statistics.
6. Applicable technical documentation and procedure IDs.
7. Potential causes, clearly identified as hypotheses.
8. Recommended follow-up actions.
9. Proposed severity classification.

## Human-in-the-Loop Requirements

The AI assistant provides decision support only.

Final incident classification, equipment intervention,
and incident closure require human authorization.

## Insufficient Evidence

If measurements or documentation are unavailable,
the assistant must explicitly state the missing information.

The assistant must not invent measurements, procedures,
root causes, or completed maintenance actions.