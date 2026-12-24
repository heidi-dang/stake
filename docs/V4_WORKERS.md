# Local offline job lifecycle
One worker, maximum sixteen retained jobs, bounded ResearchConfig inputs. Queued jobs can be cancelled; running jobs cannot be interrupted. Jobs are process-local and not restart recoverable. No HTTP integration yet. This is an initial worker implementation, not a completed HPC phase.
