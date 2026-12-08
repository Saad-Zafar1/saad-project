# Sprint 3 manual — Complete application

**Goal:** Exercise all web screens with real persistence and demonstrate the whole stack from one Compose command.  
**Owner:** Solo student.  
**Review tag:** `v0.3`.

## Student walkthrough

1. Sign in as `student`.
2. Open Resources and select tomorrow. Choose Systems Lab A and Epson Projector, then request a slot.
3. See the confirmed booking in My bookings. Cancel it and verify the state change.
4. Choose Innovation Lab for another slot. The resource holds the slot in Pending until an administrator reviews it.
5. Open Notices. Add a uniquely titled announcement and confirm it appears in the list.

## Administrator walkthrough

1. Open another browser profile and sign in as `admin`.
2. Open Admin and locate the pending Innovation Lab request.
3. Approve it. Return to the student profile and reload My bookings to see Confirmed.
4. For another request, reject it and verify the resource is free or offered to an eligible waiter.

## Quality checks

- Start from a clean test stack with `docker compose up -d --build --wait`.
- Check app health and `/docs`.
- Use the automated suite from [tests](../../tests/README.md) and the core suite from [core](../../core/README.md).
- At desktop and 390px width, check date selection, resource choices, the form, navigation, focused table scrolling and text legibility.
- Try wrong credentials, an empty booking list and an invalid calendar date. Inspect visible error and empty states.
- Record actual CI and browser evidence in the review. Complete the [Sprint 3 retrospective](../retros/sprint-3.md).
