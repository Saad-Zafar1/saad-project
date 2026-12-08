# Test manual

Run core checks with `make -C core test`. With a healthy local stack and the two demo accounts, run `python -m unittest discover -s tests -v`. Set `CAMPUSBOOK_URL` to an alternate local test address and keep the local test passwords in the process environment when using overrides.

The integration suite uses two authenticated users and checks authentication, validation, concurrent same-slot requests, waitlist promotion, ownership, Banker rejection, admin decisions and notice posting. Run only against a dedicated test stack. The tests add notices and booking history to that database.
