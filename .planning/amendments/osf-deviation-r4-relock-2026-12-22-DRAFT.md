# DRAFT: OSF deviation note: R4 resource-only re-lock (2026-12-22)

Status: DRAFT for Carter. Claude does not post to OSF. Carter edits, posts and records the posting.

## Deviation

The R4 analysis was locked in commit 76f9181efc48f10925ffed94e0b2fa814fccdefa (2026-12-13). On 2026-12-22, before
any aggregated result existed and before any QTL colocalization result was examined (125 QTL groups had
finished; they were checked only for file counts and internal consistency), the lock was moved to commit
56f77a032f87a5558b71b83e02931b484742b68e. The only frozen file that differs between the two commits is the Slurm
submission profile (`config/ta_r4/cluster_slurm/config.yaml`). The change sets four job-resource requests:

| Rule | Resource | Before | After |
|---|---|---|---|
| r4_qtl_group | wall-time limit (min) | 60 (default) | 2880 |
| r4_sim | wall-time limit (min) | 60 (default) | 1440 |
| r4_coloc_pair | memory (MB) | 8000 | 16000 |
| r4_coloc_A1 | memory (MB) | 8000 | 16000 |

## Reason

In the first production attempt, 165 QTL colocalization group jobs and 7 of the 100 simulation cells were stopped by
the 60-minute scheduler limit. These were the cells with the largest regions and the groups with the most rows. The
QTL group runner does not resume a stopped job, so these jobs cannot finish within the old limit. Colocalization jobs
reached their 8000 MB memory request. A job stopped by the scheduler is an infrastructure failure, not a refusal by
the analysis.

## What did not change

Arms, estimands, priors, thresholds, decision rules, simulation design, inputs, input checksums, software
environments and analysis code are byte-identical between the two lock commits. A wall-time limit or memory request
does not enter any computation.

## Consequence for results

Final aggregation accepts only results whose done records name the current lock commit. Every job gated on the lock
was therefore re-run under commit 56f77a03: fits, colocalization, simulation and QTL colocalization. LD panels,
catalogs and harmonized inputs were built before the lock, are checksum-pinned and were not rebuilt. Results produced
under 76f9181 were checksummed before the re-run. The re-run outputs are compared byte for byte with those checksums,
and any difference is reported. RESULT OF THE COMPARISON: [to be filled in after the re-fire].

## Sign-off

The new lock commit was confirmed by Carter on [date] (sign-off W4b-T3, recorded in the repository). The sign-off for
the previous lock is kept at `signoffs/superseded/W4b-T3_lock-76f9181.yaml`.
