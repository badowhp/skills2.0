---
name: ticket-quality
description: Use when asked to refine a work ticket or check whether a Jira or GitLab issue is ready to implement.
---
# Ticket quality

Accept a ticket key, URL, or pasted text. Read the ticket first using authorized read-only tools. Follow only links that can answer a material question. Prefer summaries and specific excerpts. If access is unavailable, assess the supplied text and say what could not be verified.

Check whether an implementer can tell:

- Who has the problem and what outcome should change.
- What fits in this ticket and what can wait. Prefer one outcome implementable in a session; split independent outcomes, not arbitrary slices.
- How to observe success, including failure cases that materially change the work.
- Which dependencies, decisions, or evidence could change scope or block delivery.

Return `Ready`, `Needs clarification`, or `Blocked`, followed by up to five material gaps. Suggest concise, observable acceptance criteria when the evidence supports them. Phrase unknown requirements as questions. Link the sources you used. Skip sections with no findings. Keep the review in chat. Do not edit tickets, pages, or comments.
