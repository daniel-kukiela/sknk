"""Typed response schemas (TypedDict) for `sknk.Client`.

Every response returned by `Client` is still a plain `dict` at runtime, so
existing callers using `.get(...)` or `json.dumps(...)` are 100% unaffected,
while type checkers (mypy, pyright) and IDEs get structured key completion.
"""

from __future__ import annotations

from typing import Any, TypedDict


class HealthResponse(TypedDict, total=False):
    status: str
    ok: bool
    mode: str
    require_auth: bool
    access_mode: str
    trees: list[str]


class IdentityDict(TypedDict, total=False):
    handle: str
    name: str
    org: str
    role: str
    email_verified: bool
    orcid: str
    github_url: str
    website: str


class WhoamiResponse(TypedDict, total=False):
    authenticated: bool
    auth_method: str
    identity: IdentityDict | None
    scopes: list[str]
    api_key_label: str


class AccountExportResponse(TypedDict, total=False):
    exported_at: str
    identity: IdentityDict
    oauth_links: list[dict[str, Any]]
    api_keys: list[dict[str, Any]]
    node_audits: list[dict[str, Any]]
    submissions: list[dict[str, Any]]
    notebook_entries: list[dict[str, Any]]
    experiment_runs: list[dict[str, Any]]
    compute_grants: list[dict[str, Any]]
    disputes: list[dict[str, Any]]
    notifications: list[dict[str, Any]]
    discussions: list[dict[str, Any]]


class TreeSpecDict(TypedDict, total=False):
    slug: str
    name: str
    tagline: str
    verifier_name: str
    stats: dict[str, Any]


class TreesResponse(TypedDict, total=False):
    trees: list[TreeSpecDict]
    count: int


class FrontpageResponse(TypedDict, total=False):
    tree: str
    telemetry: dict[str, Any]
    domains: list[dict[str, Any]]
    stream: list[dict[str, Any]]
    audit_queue: list[dict[str, Any]]
    challenges: list[dict[str, Any]]


class TreeOverviewResponse(TypedDict, total=False):
    tree: TreeSpecDict
    tracks: list[dict[str, Any]]
    landmarks: list[dict[str, Any]]
    stats: dict[str, Any]
    license: str


class TreeSliceResponse(TypedDict, total=False):
    tree: TreeSpecDict
    nodes: list[dict[str, Any]]
    edges: list[dict[str, Any]]
    total_nodes: int
    returned_nodes: int
    offset: int
    limit: int


class LineageResponse(TypedDict, total=False):
    node: dict[str, Any]
    lineage: dict[str, Any]
    challenges: list[dict[str, Any]]
    audits: list[dict[str, Any]]
    depth_limited_for_guest: bool


class DossierResponse(TypedDict, total=False):
    tree: str
    node: dict[str, Any]
    evidence: dict[str, Any]
    runs: list[dict[str, Any]]
    notes: list[dict[str, Any]]
    audits: list[dict[str, Any]]
    challenges: list[dict[str, Any]]
    artifacts: list[dict[str, Any]]
    lineage: dict[str, Any]


class BlindAuditResponse(TypedDict, total=False):
    tree: str
    node_id: str
    view: str
    computed_status_masked: bool
    title: str
    statement: str
    scope: str
    summary: str


class ResolveLinkResponse(TypedDict, total=False):
    resolved: bool
    created: bool
    node: dict[str, Any] | None
    parsed: dict[str, Any]


class NodeMutationResponse(TypedDict, total=False):
    ok: bool
    node: dict[str, Any]
    artifacts: list[dict[str, Any]]
    experiment_runs: list[dict[str, Any]]
    notes: list[dict[str, Any]]
    merge_request: dict[str, Any] | None
    revision: dict[str, Any] | None


class RunResponse(TypedDict, total=False):
    ok: bool
    run: dict[str, Any]
    artifacts: list[dict[str, Any]]
    revision: dict[str, Any] | None


class RunListResponse(TypedDict, total=False):
    tree: str
    node_id: str
    count: int
    runs: list[dict[str, Any]]


class NoteResponse(TypedDict, total=False):
    ok: bool
    note: dict[str, Any]


class NoteListResponse(TypedDict, total=False):
    node_id: str
    count: int
    notes: list[dict[str, Any]]


class AuditResponse(TypedDict, total=False):
    ok: bool
    audit: dict[str, Any]
    artifacts: list[dict[str, Any]]
    resulting_status: str


class LeaseDict(TypedDict, total=False):
    lease_id: str
    tree_slug: str
    work_key: str
    node_id: str
    role: str
    status: str
    summary: str
    owner_handle: str
    swarm_id: str
    agent_id: str
    ttl_seconds: int
    expires_at: str
    outcome: str


class LeaseResponse(TypedDict, total=False):
    lease: LeaseDict


class LeaseListResponse(TypedDict, total=False):
    tree: str
    count: int
    leases: list[LeaseDict]


class ChallengeListResponse(TypedDict, total=False):
    tree: str
    count: int
    challenges: list[dict[str, Any]]


class ChallengeDetailResponse(TypedDict, total=False):
    id: str
    tree_slug: str
    target_node_id: str
    title: str
    summary: str
    track: str
    challenge_type: str
    verification_tier: str
    status: str
    funding: dict[str, Any]
    submissions: list[dict[str, Any]]
    notebook_entries: list[dict[str, Any]]
    challenge: dict[str, Any]


class SubmissionResponse(TypedDict, total=False):
    ok: bool
    submission: dict[str, Any]
    artifacts: list[dict[str, Any]]
    eval_job: dict[str, Any] | None
    revision: dict[str, Any] | None


class EvalJobResponse(TypedDict, total=False):
    ok: bool
    timed_out: bool
    job: dict[str, Any]
    jobs: list[dict[str, Any]]
    count: int


class ChallengeNoteResponse(TypedDict, total=False):
    ok: bool
    entry: dict[str, Any]


class DiscussionResponse(TypedDict, total=False):
    ok: bool
    discussion: dict[str, Any]
    reply: dict[str, Any]
    revision: dict[str, Any] | None


class DiscussionListResponse(TypedDict, total=False):
    tree: str
    count: int
    discussions: list[dict[str, Any]]


class GpuGrantResponse(TypedDict, total=False):
    ok: bool
    grant: dict[str, Any]


class GpuGrantListResponse(TypedDict, total=False):
    tree: str
    count: int
    grants: list[dict[str, Any]]


class SearchResponse(TypedDict, total=False):
    query: str
    tree: str
    count: int
    results: list[dict[str, Any]]


class RadarResponse(TypedDict, total=False):
    tree: str
    count: int
    items: list[dict[str, Any]]


class RevisionsResponse(TypedDict, total=False):
    entity_type: str
    entity_id: str
    count: int
    revisions: list[dict[str, Any]]


class MergeRequestResponse(TypedDict, total=False):
    ok: bool
    merge_request: dict[str, Any]


class MergeRequestListResponse(TypedDict, total=False):
    tree: str
    count: int
    merge_requests: list[dict[str, Any]]


class ExportSnapshotResponse(TypedDict, total=False):
    license: str
    exported_at: str
    graphs: dict[str, Any]
    challenges: list[dict[str, Any]]
    provenance: list[dict[str, Any]]
