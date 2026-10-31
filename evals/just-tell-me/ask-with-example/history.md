## User

Check how approvals pick who may approve a request, and tell me if anything is wrong.

## Assistant

I read `ApprovalController.create`. The server always removes the requester from the approvers. It also accepts an `excludedActorIds` list from the client and adds those ids to the exclusions; it never removes ids from that list. Internal modules call the same service with their own exclusion lists. There is one decision I need from you before I change it.
