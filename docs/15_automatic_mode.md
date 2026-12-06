# Automatic mode (concept; simulated only)
Scammer -> Econet tower/network -> EcoShield check -> phone shows flagged SMS.

The request was for the SIM card to check messages. This design checks in the network instead: SIM applications
generally have very little memory and cannot be assumed to read or relabel ordinary incoming SMS or run this model.
Confirm with Econet. A basic phone cannot show colours inside its SMS app; the network could add a text tag such as "WARNING: possible scam".

Needed from Econet: access to the SMS path, verified sender IDs, consent and legal basis, latency and load testing, an appeal route for wrong flags.
Not measured: speed at network scale, accuracy on real traffic.
The green EcoCash result relies on the sender ID being verified by the network.

Business model (proposed, unvalidated): free to the user; Econet, banks or POTRAZ pay.
Privacy: never asks for PIN, never sends money, does not store balance or checked text. It would still process message text.
