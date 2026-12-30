---- MODULE shipping ----
\* A paid order goes to a worker that ships it. The worker can crash, and then the job is retried.
VARIABLES order, job
vars == <<order, job>>

Init == order = "cart" /\ job = "none"

YouPay == order = "cart" /\ order' = "paid" /\ job' = "waiting"
AWorkerPicksItUp == job = "waiting" /\ job' = "running" /\ UNCHANGED order
TheWorkerCrashes == job = "running" /\ job' = "waiting" /\ UNCHANGED order
TheParcelShips == job = "running" /\ job' = "done" /\ order' = "shipped"
Finished == order = "shipped" /\ UNCHANGED vars

Next == YouPay \/ AWorkerPicksItUp \/ TheWorkerCrashes \/ TheParcelShips \/ Finished

\* WF: a waiting job is picked up in the end. Nothing here stops the worker from crashing every time.
Spec == Init /\ [][Next]_vars /\ WF_vars(AWorkerPicksItUp) /\ WF_vars(TheParcelShips)

NoShippingBeforePayment == job # "none" => order # "cart"
PaidOrderShips == (order = "paid") ~> (order = "shipped")
====
