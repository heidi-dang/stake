# Offline job lifecycle
One worker, sixteen retained jobs and bounded configurations (at most 10,000 events per balance trace). Identical active submissions return the same job ID. A cooperative checkpoint checks cancellation and a 15-second execution deadline before each event. The result is independently reconciled; cancellation is checked once more before persistence begins. Cancellation after the persistence boundary cannot claim success. Queued cancellation and graceful explicit close are supported.

Job status includes actual processed events and configured budget; early safety termination is not misreported as full event-budget completion. The dashboard polls every second while a job is active, stops on terminal states or polling error and clears local polling state on logout. A polling error retains the job ID for manual retry.

Limits: the deadline is cooperative, not a hard subprocess kill. Database writes and verifier processing may add time after the final checkpoint. Jobs are process-local; restart recovery, persistent job metadata, lifecycle integration and independently measured cancellation latency are still required. This is not a production HPC certification.
