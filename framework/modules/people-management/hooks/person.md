---
name: people-management-person
kind: module-reference
module: people-management
load-before: Operation: person-add or person-remove with People Management enabled
---

# People Management: joiners and leavers (hooks)

Part of People Management: read `modules/people-management/module.md` first.

## person-add

After Professional Base's steps (and Meeting Cadence's 1:1 setup), for a new report or anyone the user wants to follow: offer `timeline: true` on their page (and `level`, if the rubric has levels). On a yes, set it, and note the first 1:1's baseline questions from Professional Base's `guidance.md` (First 1:1) for that meeting's prep. The timeline starts with the first 1:1 held, or the page's `timeline-start`.

## person-remove

For a leaver: `people_mgmt.py timeline freeze --person <page> --date <last day>`. Nothing is removed; the folder can be archived later as a whole, on a yes. Their notes stay private.
