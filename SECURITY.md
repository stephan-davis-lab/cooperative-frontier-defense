# Security Reporting for Cooperative Frontier Defense

*English translation of the [German original (v0.4.5)](https://github.com/stephan-davis-lab/cooperative-frontier-defense/blob/v0.4.5/SECURITY.md), December 18, 2026. The reporting policy is unchanged.*

## Confidential Reporting Channel

For confidential technical security reports concerning Cooperative Frontier Defense (CFD), you can contact the publisher at **`stephan@stephanadavis.de`**. Actual receipt of a harmless test message was confirmed on November 20, 2026. Initially, please send only a brief description, the affected version, and, if possible, a file path or hash — **no credentials, private logs, or sensitive attachments**. Ordinary email is not automatically end-to-end encrypted; for particularly sensitive information, we will agree in advance on an appropriate means of transmission. GitHub Private Vulnerability Reporting is also planned, but has not yet been identified as active or tested.

## Findings Within Scope

This policy covers the CFD file set, the synthetic L3.6.1 laboratory, the verifier, and the distributed research artifacts. Report, for example, suspected tampering with artifacts, inadvertently included private data, or a violation of the documented execution boundaries. Scientific counterfindings without security implications may be discussed publicly in accordance with [CONTRIBUTING.md](CONTRIBUTING.md). The start of operational L4 remains blocked.

In your initial message, identify the affected version or commit, the file path or hash if applicable, and briefly describe the potential impact. A sanitized synthetic example or the observed deviation is sufficient if that information can be shared safely. Sensitive details, credentials, private logs, and raw personal data belong neither in a public issue nor in a pull request. First agree on an appropriate means of transmission for confidential attachments.

## Handling Reports

The publisher, Stephan A. Davis, reviews incoming reports, identifies the affected version, and coordinates follow-up questions and any potential disclosure with the reporter. Priority is determined by the potential consequences. Any attribution by name is agreed with the reporter. Corrections are assigned to a traceable version. No fixed response time has yet been agreed. Security issues affecting a separate provider's service are the responsibility of that service's operator.
