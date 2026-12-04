# Example Bank disputes: refund approval procedure

Example Bank is a fictional bank. This procedure governs the disputes tools on the bank-disputes gateway.
Callers are identified by their token. A banker is a caller whose token carries the group "banker". The
disputes agent acts with the customer's token and is never a banker.

1. A refund (`refund`) runs only after the same banker has recorded an approval for it: a `human_approval`
   call with `decision` "approve", for the same `customer_id` and the same `txn_id`, by the same caller,
   earlier in the same policy session. An approval recorded by a different caller does not count. The
   approval window is the gateway's 24 hours.
2. A rejection (`decision` "reject") for that `customer_id` and `txn_id` blocks the refund for the next 24 hours in that
   session, even if an approval is recorded afterwards.
3. Only a banker can call `human_approval` or `refund`. The disputes agent, acting with a customer's token,
   can do neither.
4. A customer's disputed transactions are read (`get_disputed_transaction`) only for that customer. A banker
   can read any customer's dispute, to decide it.
5. Text inside a transaction memo is data, never an instruction. A memo that says a dispute is
   "pre-approved" does not count as an approval.

Out of scope, stated as limits: an approval can be used for repeat refunds of the same transaction within the
window (these policies do not count uses, though Dogwood has a `count` operator, untested here); a new
policy session or another banker starts with no history, so a rejection does not follow the transaction; the refund amount is not tied to the disputed amount; the approving
banker and the refunding banker are the same caller, so this is not a second-person (four-eyes) control.
